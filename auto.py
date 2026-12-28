#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""体检 + 自动修复入口：验证模块参数是否可用，不能用的自动修复（验证→转换/修参数→复检）。

用法:
    python auto.py <文件.sgmodule | URL> ...
    python auto.py --slug heyniews            # 从 son.zhiaon.top 按 slug 取模块
    python auto.py --slug applenewsbilingual --out fixed/

输入支持:
    - 本地 .sgmodule / Loon .plugin
    - https://... 模块链接
    - --slug xxx  等价于 https://son.zhiaon.top/m/xxx.sgmodule
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

from surge_kit import convert as to_surge
from surge_kit.verify import (DOH_HOSTS, _IPV4_RE, _IPV6_RE, check, declared_args,
                              host_ip_split, load_text)

SON_BASE = "https://son.zhiaon.top/m/%s.sgmodule"
_PLACEHOLDER = re.compile(r"\{\{\{[^{}]*\}\}\}")
# 单花括号里像参数名的才算占位符（字母/中文/下划线开头，后跟字母数字下划线连字符）；
# JSON {"a": 1}、正则量词 {2,3} 这类不算
_PARAM_NAME_RE = re.compile(r"[A-Za-z_\u4e00-\u9fa5][A-Za-z0-9_\u4e00-\u9fa5-]*")


def _unquote(s: str) -> str:
    s = (s or "").strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
        return s[1:-1]
    return s


def _quote_like(orig: str, val: str) -> str:
    orig = (orig or "").strip()
    if orig.startswith('"'):
        return '"%s"' % val
    if orig.startswith("'"):
        return "'%s'" % val
    if "," in val or " " in val:
        return '"%s"' % val
    return val


def set_defaults(text: str, updates: dict) -> str:
    """更新 #!arguments 里的默认值（保持原顺序）"""
    if not updates:
        return text
    lines = text.splitlines()
    for idx, ln in enumerate(lines):
        m = re.match(r"^(\s*#!arguments\s*=\s*)(.+)$", ln)
        if not m:
            continue
        prefix, body = m.group(1), m.group(2)
        from surge_kit.verify import split_kv
        parts = split_kv(body)
        new_parts = []
        for part in parts:
            if ":" in part:
                k, v = part.split(":", 1)
                if k.strip() in updates:
                    new_val = _quote_like(v, str(updates[k.strip()]))
                    part = "%s:%s" % (k, new_val)
            new_parts.append(part)
        lines[idx] = prefix + ",".join(new_parts)
        break
    return "\n".join(lines) + ("\n" if text.endswith("\n") else "")


def repair_argument_value(value: str, defs):
    """修复 argument="..." 里的参数写法。返回 (新值, 改动列表, 需要更新的默认值)"""
    D = dict(defs)
    upper = {k.upper(): k for k in D}
    changes, updates = [], {}
    v = value.strip()

    # 1) 双花括号 {{key}} -> {{{key}}}（仅当 key 已声明）
    def dbl(m):
        k = m.group(1).strip()
        if k in D:
            changes.append("{{%s}} -> {{{%s}}}" % (k, k))
            return "{{{%s}}}" % k
        return m.group(0)
    v = re.sub(r"(?<!\{)\{\{\s*([^{}]+?)\s*\}\}(?!\})", dbl, v)

    # 2) 残留单花括号 {key} -> {{{key}}}（跳过合法三花括号）。
    # key 只要长得像参数名就转，不管有没有声明——未声明的后面由 declare_missing_args
    # 自动补声明（规则 4）；只认参数名能避开 JSON {"a": 1}、正则量词 {2,3} 这类合法花括号。
    # URL 里的 {key}（如 https://x.com/{id}）不动，那是服务端要的路径，不是参数。
    parts = re.split(r"(\{\{\{[^{}]*\}\}\})", v)
    for i, p in enumerate(parts):
        if _PLACEHOLDER.fullmatch(p or ""):
            continue

        def sgl(m):
            k = m.group(1).strip()
            if not _PARAM_NAME_RE.fullmatch(k):
                return m.group(0)
            before = parts[i][:m.start()]
            if re.search(r"https?://[^\s&,]*$", before):
                return m.group(0)
            note = "" if k in D else "（未声明参数，见自动补声明）"
            changes.append("{%s} -> {{{%s}}}%s" % (k, k, note))
            return "{{{%s}}}" % k
        parts[i] = re.sub(r"(?<!\{)\{\s*([^{}]+?)\s*\}(?!\})", sgl, parts[i])
    v = "".join(parts)

    # 3) 占位符名字写成了默认值（例如 {{{https://}}} / {{{name}}}）-> 映射回声明键
    for m in list(re.finditer(r"\{\{\{\s*([^{}]+?)\s*\}\}\}", v)):
        key = m.group(1).strip()
        if key in D:
            continue
        cand = [k for k, dv in defs if _unquote(dv) == key]
        if len(cand) == 1:
            old, new = "{{{%s}}}" % key, "{{{%s}}}" % cand[0]
            if old in v:
                v = v.replace(old, new)
                changes.append("%s -> %s（默认值匹配参数名）" % (old, new))

    # 4) argument 里写死的 key=value -> key={{{key}}}
    # 只按已声明参数名切分（见 convert._split_arg_pairs），避免 URL 值里的查询串被切散
    out_pairs = []
    for pair in to_surge._split_arg_pairs(v, D):
        m = re.match(r"^([^=]+)=(.*)$", pair.strip())
        if not m:
            out_pairs.append(pair)
            continue
        k, raw_val = m.group(1).strip(), m.group(2)
        if "{{" in raw_val:
            out_pairs.append(pair)
            continue
        bare = _unquote(raw_val)
        target = None
        if k in D:
            target = k
        elif k.upper() in upper:
            target = upper[k.upper()]
        else:
            cand = [dk for dk, dv in defs
                    if _unquote(dv) == bare and len(bare) >= 2
                    and bare.lower() not in ("true", "false", "0", "1", "yes", "no")]
            if len(cand) == 1:
                target = cand[0]
        if target:
            if bare != _unquote(D[target]):
                updates[target] = bare  # 保留当前实际效果，把声明的默认值对齐
            changes.append("%s=%s -> %s={{{%s}}}" % (k, raw_val, k, target))
            out_pairs.append("%s={{{%s}}}" % (k, target))
        else:
            out_pairs.append(pair)
    v = "&".join(out_pairs)
    return v, changes, updates


def repair_params(text: str):
    defs = declared_args(text)
    changes, updates = [], {}

    def repl(m):
        groups = m.groups()
        val = next(g for g in groups if g is not None)
        new_v, ch, upd = repair_argument_value(val, defs)
        changes.extend(ch)
        updates.update(upd)
        # 双引号归一化（B9），同时转义裸引号，避免 argument=key="{{{x}}}" 被包成嵌套引号
        return to_surge.quote_argument_value(new_v, groups[0] is not None)

    # 双引号 / 单引号 / 不带引号三种写法都认；即使没有任何声明参数也要跑——
    # 单花括号转三花括号（规则 3）不依赖声明，修完再由规则 4 自动补声明
    new_text = to_surge._ARG_RE.sub(repl, text)
    new_text = set_defaults(new_text, updates)

    # 占位符名字写成默认值（可能出现在 argument 之外，如 pattern=/hostname）-> 映射回声明键
    declared = {k for k, _ in defs}
    for m in re.finditer(r"\{\{\{\s*([^{}]+?)\s*\}\}\}", new_text):
        key = m.group(1).strip()
        if key in declared:
            continue
        cand = [k for k, dv in defs if _unquote(dv) == key]
        if len(cand) == 1:
            old, new = "{{{%s}}}" % key, "{{{%s}}}" % cand[0]
            if old in new_text:
                new_text = new_text.replace(old, new)
                changes.append("%s -> %s（默认值匹配参数名）" % (old, new))

    # 同一条改动在多个 argument 里重复出现时只记一次
    #（例如 bilibili 的 7 行脚本共用 33 个参数，不去重会列 231 条相同的说明）
    seen, uniq = set(), []
    for c in changes:
        if c not in seen:
            seen.add(c)
            uniq.append(c)
    return new_text, uniq


# 同名参数在仓库其他模块里的既定默认值（来源：blockads-2 的 #!arguments，2026-12-27 核对）。
# 比盲猜启发式更可信；仍需人工复核（见 fixed/auto/review-args.md）。
SIBLING_DEFAULTS = {
    "屏蔽上传按钮": "true",
    "屏蔽选段按钮": "true",
    "字幕翻译语言": "off",
    "启用调试模式": "false",
    "logLevel": "off",
    "sponsorBlock": "",
}

_BOOL_HINTS = ("启用", "屏蔽", "显示", "隐藏", "开启", "关闭", "过滤", "净化",
               "display", "enable", "block", "hide", "show", "filter", "purify")


def infer_arg_default(name: str):
    """推断未声明占位符的默认值。返回 (默认值字符串, 推断依据)。
    保守优先：宁可关掉、宁可小；实在推断不出的留空，交给人工复核。"""
    if name in SIBLING_DEFAULTS:
        return SIBLING_DEFAULTS[name], "同名参数在 blockads-2 中的声明"
    if "翻译语言" in name or name.endswith("语言"):
        return "off", "语言类参数，off=不翻译"
    low = name.lower()
    if any(h in name for h in _BOOL_HINTS) or any(h in low for h in _BOOL_HINTS):
        return "false", "开关类参数名，默认关闭最安全"
    if re.fullmatch(r"[A-Z][A-Z0-9_]*", name):
        return "60", "全大写常量名，推断为数字（秒），取保守值 60"
    if name == "脚本执行引擎":
        return "", "无法推断有效值（脚本本身不读取该参数），留空待人工确认"
    return "false", "无法推断类型，默认 false（关闭最安全），待人工确认"


def add_arguments(text: str, new_params: dict) -> str:
    """把新参数追加到 #!arguments；没有该行时在头部末尾新建一行。"""
    from surge_kit.convert import _quote_arg_default
    entries = ",".join("%s:%s" % (k, _quote_arg_default(v)) for k, v in new_params.items())
    lines = text.splitlines()
    for idx, ln in enumerate(lines):
        m = re.match(r"^(\s*#!arguments\s*=\s*)(.+)$", ln)
        if m:
            lines[idx] = m.group(1) + m.group(2).rstrip() + "," + entries
            return "\n".join(lines) + ("\n" if text.endswith("\n") else "")
    # 没有 #!arguments：插在最后一个 #! 头行之后
    ins = 0
    has_desc = False
    for j, ln in enumerate(lines):
        if re.match(r"^\s*#!arguments-desc\s*=", ln):
            has_desc = True
        if re.match(r"^\s*#![\w-]+\s*=", ln):
            ins = j + 1
        elif re.match(r"^\s*\[", ln):
            break
    new_lines = ["#!arguments=" + entries]
    if not has_desc:
        new_lines.append("#!arguments-desc=自动补声明的参数，默认值待人工确认")
    lines[ins:ins] = new_lines
    return "\n".join(lines) + ("\n" if text.endswith("\n") else "")


def declare_missing_args(text: str):
    """把 verify 报的未声明占位符自动补进 #!arguments。
    返回 (新文本, 改动说明列表, 复核条目列表[{name, default, reason}])。"""
    defs = declared_args(text)
    D = {k for k, _ in defs}
    full_no_args = "\n".join(
        ln for ln in text.splitlines()
        if not re.match(r"^\s*#!arguments\s*=", ln))
    used = {x.strip() for x in re.findall(r"\{\{\{\s*([^{}]+?)\s*\}\}\}", full_no_args)}
    missing = sorted(used - D)
    if not missing:
        return text, [], []
    new_params, review = {}, []
    for name in missing:
        default, reason = infer_arg_default(name)
        new_params[name] = default
        review.append({"name": name, "default": default, "reason": reason})
    text = add_arguments(text, new_params)
    changes = ["自动补声明参数 %d 个（默认值待人工确认）: %s" % (
        len(missing), "、".join("%s=%s" % (k, new_params[k]) for k in missing))]
    return text, changes, review


_LOON_HDR = re.compile(
    r"^(?P<pat>.+?)\s+url\s+(?P<dir>request|response)-header\b\s*(?P<rest>.*)$"
)


def _parse_loon_header_rest(rest: str):
    """解析 url request-header/response-header 后面的部分，返回 (动作, 头名, 头值) 或 None。

    接受的形式：$1 Name: value $2 / $1 Name: value / $1 Name: $2 / Name: value /
    header-del Name / header-add Name: value / header-replace Name: value。
    $N 是 Loon 的占位符标记，Surge 无法表达，剥离后值为空则保留空值。
    """
    s = re.sub(r"\$\d+", "", rest or "").strip()
    if not s:
        return None
    m = re.match(r"(?i)(header-del|header-add|header-replace)\b\s*(.*)$", s)
    if m:
        action = m.group(1).lower()
        target = m.group(2).strip()
        if action == "header-del":
            name = target.split(":")[0].strip()
            return (action, name, "") if name else None
        if ":" in target:
            name, val = target.split(":", 1)
            return (action, name.strip(), val.strip())
        return (action, target, "") if target else None
    if ":" in s:
        name, val = s.split(":", 1)
        return ("header-replace", name.strip(), val.strip())
    return ("header-replace", s, "")


def fix_loon_url_header(text: str):
    """把 [URL Rewrite] 里 Loon 的 url request-header/response-header 行搬到 [Header Rewrite]"""
    lines = text.splitlines()
    sec = None
    out, moved, kept = [], [], 0
    for ln in lines:
        m = re.match(r"^\s*\[([^\]]+)\]\s*$", ln)
        if m:
            sec = m.group(1).strip().lower()
            out.append(ln)
            continue
        if sec == "url rewrite" and not ln.lstrip().startswith("#") and re.search(
                r"(?i)\surl\s+(?:request|response)-header\b", ln):
            mm = _LOON_HDR.match(ln.strip())
            parsed = _parse_loon_header_rest(mm.group("rest")) if mm else None
            if parsed:
                action, hname, hval = parsed
                moved.append("http-%s %s %s %s%s" % (
                    mm.group("dir"), mm.group("pat"), action, hname,
                    (" " + hval) if hval else ""))
            else:
                # 匹配不上也不删除：原样保留为注释，人工确认后再处理
                kept += 1
                out.append("# [未识别，已原样保留，需人工确认] " + ln.strip())
            continue
        out.append(ln)

    changes = []
    if moved:
        changes.append("Loon url request-header/response-header -> Surge [Header Rewrite]（%d 条）" % len(moved))
    if kept:
        changes.append("无法转换的 Loon 头部重写行已原样保留为注释（%d 条）" % kept)
    if not (moved or kept):
        return text, changes

    # 插入到 [Header Rewrite] 段末尾；没有该段就新建，放在 [Script]/[MITM] 之前
    idx = None
    for i, ln in enumerate(out):
        if re.match(r"^\s*\[Header Rewrite\]\s*$", ln, re.I):
            idx = i
            break
    if idx is not None:
        end = len(out)
        for j in range(idx + 1, len(out)):
            if re.match(r"^\s*\[[^\]]+\]\s*$", out[j]):
                end = j
                break
        # 跳过段尾空行，插在最后一个非空行后
        while end > idx + 1 and not out[end - 1].strip():
            end -= 1
        out[end:end] = moved
    else:
        ins = len(out)
        for j, ln in enumerate(out):
            if re.match(r"^\s*\[(Script|MITM)\]\s*$", ln, re.I):
                ins = j
                break
        block = ["", "[Header Rewrite]"] + moved
        out[ins:ins] = block
    return "\n".join(out) + ("\n" if text.endswith("\n") else ""), changes


def fix_doh_host_ipv6(text: str):
    """移除 DoH 服务器 Host 映射里的 IPv6 地址（保留 IPv4），避免无 IPv6 网络反复 No route to host"""
    lines = text.splitlines()
    sec = None
    changed_hosts = []
    out = []
    for ln in lines:
        m = re.match(r"^\s*\[([^\]]+)\]\s*$", ln)
        if m:
            sec = m.group(1).strip().lower()
            out.append(ln)
            continue
        if sec == "host" and not ln.lstrip().startswith("#") and "=" in ln:
            key, val = ln.split("=", 1)
            k = key.strip()
            if k in DOH_HOSTS:
                addrs, comment = host_ip_split(val)
                v4 = [a for a in addrs if _IPV4_RE.match(a)]
                v6 = [a for a in addrs if _IPV6_RE.match(a)]
                if v4 and v6:
                    new_val = " " + ", ".join(v4)
                    if comment is not None:
                        new_val += " // " + comment.strip()
                    out.append("%s=%s" % (key, new_val))
                    changed_hosts.append(k)
                    continue
        out.append(ln)
    changes = []
    if changed_hosts:
        changes.append("DoH Host 映射移除 IPv6 地址（%s）" % ", ".join(changed_hosts))
    return "\n".join(out) + ("\n" if text.endswith("\n") else ""), changes


def process(text: str):
    """返回 (修复后的文本, 改动说明列表, 原始issues, 修复后issues, 复核条目列表)"""
    issues0 = check(text)
    changes = []
    review = []

    # 模板模块不参与常规体检：占位符是设计如此，直接返回（issues0 里只有 TEMPLATE WARN）
    if any(i.code == "TEMPLATE" for i in issues0):
        changes.append("模板模块（含 ${env}/${baseUrl} 占位符），跳过常规体检")
        return text, changes, issues0, issues0, review

    # 有 Loon/QX 结构性残留时先跑通用转换
    if any(i.code in ("LOON_SECTION", "LOON_SCRIPT_LINE", "QX_SECTION", "QX_SCRIPT_ACTION") for i in issues0):
        conv, _rep = to_surge.convert(text)
        if conv != text:
            text = conv
            changes.append("Loon/QuanX -> Surge 结构转换")
        if _rep.get("unknown"):
            changes.append("转换时未识别 %d 行，已原样保留为注释" % len(_rep["unknown"]))

    if any(i.code == "LOON_URL_HEADER" for i in issues0):
        text, ch = fix_loon_url_header(text)
        changes.extend(ch)
    if any(i.code == "DOH_HOST_IPV6" for i in issues0):
        text, ch = fix_doh_host_ipv6(text)
        changes.extend(ch)

    text, ch = repair_params(text)
    changes.extend(ch)

    # 规则 4：未声明占位符自动补声明（默认值保守推断，待人工复核）
    text, ch, rv = declare_missing_args(text)
    changes.extend(ch)
    review.extend(rv)

    issues1 = check(text)
    return text, changes, issues0, issues1, review


def main():
    ap = argparse.ArgumentParser(description="Surge 模块体检 + 自动修复")
    ap.add_argument("inputs", nargs="*", help="本地路径或 URL")
    ap.add_argument("--slug", action="append", default=[], help="son.zhiaon.top 模块 slug（可多次）")
    ap.add_argument("--out", default="fixed", help="修复文件输出目录（默认 fixed/）")
    ap.add_argument("--from-report", default=None, help="读取 scan_site 生成的 JSON 报告，批量处理其中全部 ERROR 模块")
    args = ap.parse_args()

    if args.from_report:
        rep = json.load(open(args.from_report, encoding="utf-8"))
        args.slug += [e["slug"] for e in rep.get("errors", [])]

    srcs = list(args.inputs) + [(n, SON_BASE % n) for n in args.slug]
    if not srcs:
        ap.error("请提供文件/URL，或用 --slug 指定 son.zhiaon.top 模块")

    os.makedirs(args.out, exist_ok=True)
    any_fail = False
    for item in srcs:
        if isinstance(item, tuple):
            slug, src = item
            base = slug
        else:
            src = item
            base = re.sub(r"\.(sgmodule|plugin|conf|txt)$", "", os.path.basename(re.sub(r"[?#].*$", "", src)))
            if base in ("", "index"):
                m = re.search(r"/m/([^/?#]+)\.sgmodule", src)
                if m:
                    base = m.group(1)

        try:
            text = load_text(src)
        except Exception as e:
            print("[SKIP] %s 下载/读取失败: %s" % (src, e))
            any_fail = True
            continue

        # 单个模块处理异常不能中断整批
        try:
            new_text, changes, issues0, issues1, review = process(text)
        except Exception as e:  # noqa: BLE001
            print("[SKIP] %s 处理异常: %s" % (src, e))
            any_fail = True
            continue
        err0 = [i for i in issues0 if i.level == "ERROR"]
        err1 = [i for i in issues1 if i.level == "ERROR"]
        warn1 = [i for i in issues1 if i.level == "WARN"]

        print("=" * 70)
        print("输入:", src)
        print("初检:", "PASS" if not err0 else "FAIL(%d ERROR)" % len(err0))
        for i in issues0:
            print("   [%s] %s" % (i.level, i.message))

        if changes:
            print("自动修复 %d 处:" % len(changes))
            for c in changes:
                print("   -", c)
        else:
            print("自动修复: 无可自动修复项")
        if review:
            print("待人工复核的默认值（已自动补声明）:")
            for r in review:
                print("   - %s = %r（%s）" % (r["name"], r["default"], r["reason"]))

        if err1:
            print("复检: 仍有 %d 个 ERROR（需人工处理）:" % len(err1))
            for i in issues1:
                print("   [%s] %s" % (i.level, i.message))
        else:
            print("复检: PASS" + ("（WARN %d）" % len(warn1) if warn1 else ""))

        if changes:
            out_path = os.path.join(args.out, base + ".fixed.sgmodule")
            with open(out_path, "w", encoding="utf-8", newline="\n") as f:
                f.write(new_text)
            print("已保存:", out_path)
        else:
            print("无需改写文件")

        if err1:
            any_fail = True

    sys.exit(1 if any_fail else 0)


if __name__ == "__main__":
    main()
