#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""多源自动体检 + 自动修复（GitHub Actions 定时跑，无需人工介入）。

- 收录源见 sources.json：son.zhiaon.top + 若干 GitHub 仓库源
- son 源按 updatedAt、GitHub 源按文件 blob sha 只下载新增/有变化的模块（其余用缓存）
- 对全部模块做参数/语法体检：没问题的跳过；有 ERROR 的自动修复
- 修复成功的写入 fixed/auto/<slug>.fixed.sgmodule；修不了的写入 fixed/auto/needs-manual/
- 生成 fixed/auto/INDEX.md：所有"有问题的模块"清单 + 可直接安装的修复链接
- 同时写 fixed/auto/status.json 记录最近一次检查

用法:
    python auto_site_fix.py --out fixed/auto --base-url https://raw.githubusercontent.com/PurrDuet/Smt/main
    python auto_site_fix.py --index-file ../son_modules.json --mods-dir ../son_mods   # 离线测试（son 用本地索引）
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime
import json
import os
import re
import sys
import traceback
import urllib.request
from urllib.parse import quote

from auto import process
from sources import (dedupe_entries, enrich_from_text, github_entries,
                     github_token, list_github_modules, load_sources)
from surge_kit.verify import check

INDEX_URL = "https://son.zhiaon.top/data/modules.json"
SON_RAW_URL = "https://son.zhiaon.top/m/%s.sgmodule"
SOURCES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sources.json")
# son.zhiaon.top 在 Cloudflare 后面，对 curl/python 之类 UA 会返回 403；必须用浏览器 UA
UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "application/json,text/plain,*/*",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}


def http_get(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    return op.open(req, timeout=30).read().decode("utf-8", "replace")


def load_index(index_url: str, index_file: str | None):
    if index_file:
        return json.load(open(index_file, encoding="utf-8"))
    return json.loads(http_get(index_url))


def son_entries(index):
    """son 索引条目补全：站点 modules.json 已不再带 rawUrl 字段（实测 1869 条全无），
    按站内固定格式补上；不补的话新增/更新的模块永远下载不到（之前是 KeyError 被吞掉，
    静默走旧缓存，新模块一直 UNKNOWN）。

    同时给每条打上 source/sig，供多源统一流程使用。"""
    out = []
    for m in index:
        e = dict(m)
        e["rawUrl"] = m.get("rawUrl") or SON_RAW_URL % m["slug"]
        e["sig"] = str(m.get("updatedAt") or "")
        e["source"] = "son"
        e["source_label"] = "son.zhiaon.top"
        out.append(e)
    return out


def load_all_indexes(son_index, sources_path: str):
    """把各源的条目拼成一份统一 index（son 在前，去重时 son 优先做主条目）。

    返回 (combined_index, source_errors, listed_sources)。
    son 失败是致命的（由调用方抛异常）；单个 GitHub 源失败只记入
    source_errors 并跳过该源，不中断整批。"""
    configs = load_sources(sources_path)
    token = github_token()
    index = []
    errors = []
    listed = set()
    index.extend(son_entries(son_index))
    listed.add("son")
    for cfg in configs:
        if cfg.get("type") != "github-repo":
            continue
        sid = cfg["id"]
        try:
            items = list_github_modules(cfg, token)
            index.extend(github_entries(cfg, items))
            listed.add(sid)
        except Exception as e:  # noqa: BLE001
            errors.append({"source": sid, "error": str(e)[:200]})
            print("源 %s 跳过: %s" % (sid, e))
    # 全局 slug 唯一：同名冲突时后者加源后缀（正常情况下 namespaced slug 不会撞）
    seen = set()
    for e in index:
        if e["slug"] in seen:
            e["slug"] = "%s__%s" % (e["slug"], e.get("source") or "src")
        seen.add(e["slug"])
    return index, errors, listed


def cache_path_for(mods_dir: str, m) -> str:
    """按源隔离的缓存路径：cache/mods/<源>/<slug>.sgmodule。"""
    return os.path.join(mods_dir, m.get("source") or "son", m["slug"] + ".sgmodule")


def prune_cache(mods_dir: str, expected_paths, listed_sources):
    """清掉旧缓存文件：顶层扁平文件（son 旧位置，已迁移到 cache/mods/son/），
    以及本次成功列出过的源目录下、不在本次索引里的文件。
    未成功列出的源不动（可能是该源这次失败，缓存留着下次用）。"""
    removed = []
    if not os.path.isdir(mods_dir):
        return removed
    for fn in os.listdir(mods_dir):
        fp = os.path.join(mods_dir, fn)
        if os.path.isfile(fp) and fn.endswith(".sgmodule") and fp not in expected_paths:
            os.remove(fp)
            removed.append(fp)
    for sid in listed_sources:
        d = os.path.join(mods_dir, sid)
        if not os.path.isdir(d):
            continue
        for fn in os.listdir(d):
            fp = os.path.join(d, fn)
            if os.path.isfile(fp) and fn.endswith(".sgmodule") and fp not in expected_paths:
                os.remove(fp)
                removed.append(fp)
    return removed


def sync_mods(index, mods_dir: str, meta_path: str, refresh: bool = False):
    """只下载新增 / updatedAt 变化的模块，返回 (fetched, cached, errors)"""
    os.makedirs(mods_dir, exist_ok=True)
    os.makedirs(os.path.dirname(meta_path) or ".", exist_ok=True)
    meta = {}
    if os.path.exists(meta_path):
        try:
            meta = json.load(open(meta_path, encoding="utf-8"))
        except Exception:  # noqa: BLE001
            meta = {}

    def one(m):
        slug = m["slug"]
        p = cache_path_for(mods_dir, m)
        sig = str(m.get("sig") or m.get("updatedAt") or "")
        have = os.path.exists(p) and os.path.getsize(p) > 0
        if not refresh and have and (slug not in meta or meta.get(slug) == sig):
            return ("cached", slug, sig)
        try:
            text = http_get(m["rawUrl"])
            os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            return ("fetched", slug, sig)
        except Exception as e:  # noqa: BLE001
            if have:
                # 有本地文件但下载失败：返回旧签名（没有旧签名就返回空串），
                # 调用方只有 sig 非空才写 meta；否则下次还会重试，不会把新签名
                # 写进 meta 造成永久脏缓存（之前是 meta.get(slug) or sig，
                # 无旧 meta 时直接把新签名写进去，之后再也不重试）
                return ("cached", slug, str(meta.get(slug) or ""))
            return ("err:" + str(e)[:60], slug, sig)

    stats = {"fetched": 0, "cached": 0, "err": 0}
    errs = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
        for kind, slug, sig in ex.map(one, index):
            if kind.startswith("err:"):
                stats["err"] += 1
                errs.append((slug, kind[4:]))
            else:
                stats[kind] += 1
                if sig:
                    meta[slug] = sig
    # 清掉已下线模块的元信息
    valid = {m["slug"] for m in index}
    meta = {k: v for k, v in meta.items() if k in valid}
    with open(meta_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, ensure_ascii=False, indent=0, sort_keys=True)
    return stats, errs


def author_of(m) -> str:
    return (m.get("author") or "?").split("[")[0].strip()


def esc(s: str) -> str:
    return (s or "").replace("|", "\\|").replace("\n", " ")


def one_line(s, limit: int = 140) -> str:
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= limit else s[:limit - 1] + "…"


def load_extras(path: str):
    """手动维护的额外条目（不在 son.zhiaon.top 索引里、但已转换好的模块）。"""
    if not path or not os.path.exists(path):
        return []
    try:
        data = json.load(open(path, encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return []
    return data if isinstance(data, list) else []


def build_catalog(now: str, index, problems, ok: int, checked=None, extras=None, templates=None,
                  source_stats=None):
    """给安装页用的全量模块目录：名称/作者/分类/标签/描述 + 体检状态 + 来源。

    每个条目带 source（来源 id 列表，去重后可能多个）和 raw_url（原模块直链，
    前端用它做非 son 源的安装回退链接）。"""
    prob = {e["slug"]: e for e in problems}
    tpl = set(templates or [])
    items = []
    cat_count = {}
    fixed_n = fail_n = unknown_n = template_n = 0
    for m in index:
        slug = m.get("slug")
        if not slug:
            continue
        cat = ((m.get("category") or {}).get("name") or "其他").strip() or "其他"
        tags = [str(t) for t in (m.get("tags") or [])][:8]
        item = {
            "slug": slug,
            "name": (m.get("name") or slug).strip(),
            "author": author_of(m),
            "category": cat,
            "tags": tags,
            "desc": one_line(m.get("description"), 140),
            "source": m.get("sources", [m.get("source", "son")]),
            "raw_url": m.get("rawUrl") or "",
        }
        e = prob.get(slug)
        if e and e.get("status") == "FIXED":
            item["status"] = "FIXED"
            item["install_url"] = e.get("install_url") or ""
            item["changes"] = e.get("changes") or []
            fixed_n += 1
        elif e:
            item["status"] = "FAIL"
            item["errors"] = e.get("errors") or []
            fail_n += 1
        elif slug in tpl:
            # 模板模块：占位符是设计如此，不计入 FAIL；不给安装链接（装了也用不了）
            item["status"] = "TEMPLATE"
            item["note"] = "模板模块（含 ${env}/${baseUrl} 占位符），需实例化后使用"
            template_n += 1
        elif checked is not None and slug not in checked:
            item["status"] = "UNKNOWN"
            unknown_n += 1
        else:
            item["status"] = "OK"
        cat_count[cat] = cat_count.get(cat, 0) + 1
        items.append(item)

    # 额外收录：不在 son 索引里、但已经人工/工具转换好的模块（排在最前面）
    seen = {it["slug"] for it in items}
    extra_items = []
    for x in (extras or []):
        slug = x.get("slug")
        if not slug or slug in seen:
            continue
        seen.add(slug)
        cat = (x.get("category") or "其他").strip() or "其他"
        status = x.get("status") or "FIXED"
        item = {
            "slug": slug,
            "name": (x.get("name") or slug).strip(),
            "author": x.get("author") or "",
            "category": cat,
            "tags": [str(t) for t in (x.get("tags") or [])][:8],
            "desc": one_line(x.get("desc"), 140),
            "status": status,
            "extra": True,
            "source": ["extra"],
            "raw_url": x.get("source_url") or "",
        }
        if status == "FIXED":
            item["install_url"] = x.get("install_url") or ""
            item["changes"] = x.get("changes") or []
            if x.get("aliases"):
                item["aliases"] = x.get("aliases") or []
            if x.get("source_url"):
                item["source_url"] = x.get("source_url")
            fixed_n += 1
        elif status == "FAIL":
            item["errors"] = x.get("errors") or []
            fail_n += 1
        else:
            unknown_n += 1
        cat_count[cat] = cat_count.get(cat, 0) + 1
        extra_items.append(item)

    items = extra_items + items
    categories = [{"name": k, "count": v} for k, v in sorted(cat_count.items(), key=lambda kv: (-kv[1], kv[0]))]
    stats_out = dict(source_stats or {})
    if extra_items:
        # 手动收录也进按源统计，否则前端按源筛选时会把它藏起来
        ex = {"label": "手动收录", "total": len(extra_items), "ok": 0,
              "fixed": 0, "fail": 0, "templates": 0, "unknown": 0}
        for it in extra_items:
            if it["status"] == "FIXED":
                ex["fixed"] += 1
            elif it["status"] == "FAIL":
                ex["fail"] += 1
            else:
                ex["unknown"] += 1
        stats_out["extra"] = ex
    return {
        "checked_at": now,
        "total": len(items),
        "ok": ok,
        "fixed": fixed_n,
        "fail": fail_n,
        "unknown": unknown_n,
        "templates": template_n,
        "sources": stats_out,
        "categories": categories,
        "items": items,
    }


def _record_failed(m, text, out_dir, rel_out, problems, errors):
    """run() 里单个模块体检/修复抛异常时：原文存入 needs-manual，记为 FAIL 条目。"""
    slug = m["slug"]
    rel = "needs-manual/%s.sgmodule" % slug
    dst = os.path.join(out_dir, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    problems.append({
        "slug": slug, "name": m.get("name") or slug, "author": author_of(m),
        "source": m.get("rawUrl") or "https://son.zhiaon.top/m/%s.sgmodule" % slug,
        "sources": m.get("sources", [m.get("source", "son")]),
        "original_errors": ["CHECK_ERROR"],
        "changes": [],
        "status": "FAIL", "errors": errors, "install_url": "",
        "path": "%s/%s" % (rel_out, rel),
    })


def run(index, mods_dir: str, out_dir: str, base_url: str, extras=None, source_errors=None,
        source_labels=None):
    # GitHub runner 是 UTC；页面和 INDEX 面向北京时间，统一按 UTC+8 记录
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d %H:%M")
    base = base_url.rstrip("/")
    out_base = os.path.basename(os.path.normpath(out_dir)) or "auto"
    # 输出链接前缀要包含 out_dir 相对仓库根的路径（如 fixed/auto）
    rel_out = out_dir.replace("\\", "/").strip("/")
    if rel_out.startswith("./"):
        rel_out = rel_out[2:]

    problems = []
    ok = 0
    modules = {}
    checked = set()
    templates = set()
    outcomes = {}
    review_by_slug = {}
    for m in index:
        slug = m["slug"]
        modules[slug] = [m.get("name") or slug, author_of(m)]
        p = cache_path_for(mods_dir, m)
        try:
            text = open(p, encoding="utf-8", errors="replace").read()
        except FileNotFoundError:
            outcomes[slug] = "UNKNOWN"
            continue
        checked.add(slug)
        # 单个模块体检/修复异常不能中断整批：原文存入 needs-manual，记为 FAIL 后继续
        try:
            issues = check(text)
            errs = [i for i in issues if i.level == "ERROR"]
        except Exception as e:  # noqa: BLE001
            _record_failed(m, text, out_dir, rel_out, problems,
                           ["体检异常（已跳过）: %s" % str(e)[:120]])
            outcomes[slug] = "FAIL"
            continue
        # 模板模块：不计入问题，不进 needs-manual，不计入 ok（ok 只算真正能装的）；
        # 只记入模板集合，由 build_catalog 单独统计
        if any(i.code == "TEMPLATE" for i in issues):
            templates.add(slug)
            outcomes[slug] = "TEMPLATE"
            continue
        if not errs:
            ok += 1
            outcomes[slug] = "OK"
            continue

        try:
            new_text, changes, _i0, issues1, review = process(text)
        except Exception as e:  # noqa: BLE001
            _record_failed(m, text, out_dir, rel_out, problems,
                           ["修复异常（已跳过）: %s" % str(e)[:120]])
            outcomes[slug] = "FAIL"
            continue
        if review:
            review_by_slug[slug] = review
        left = [i.message for i in issues1 if i.level == "ERROR"]
        entry = {
            "slug": slug, "name": m.get("name") or slug, "author": author_of(m),
            "source": m.get("rawUrl") or "https://son.zhiaon.top/m/%s.sgmodule" % slug,
            "sources": m.get("sources", [m.get("source", "son")]),
            "original_errors": sorted({i.code for i in errs}),
            "changes": changes,
        }
        if left:
            rel = "needs-manual/%s.sgmodule" % slug
            entry.update(status="FAIL", errors=left, install_url="")
        else:
            rel = "%s.fixed.sgmodule" % slug
            # 文件名可能含中文/空格，安装链接里做 URL 编码（son 的纯 ASCII slug 不受影响）
            entry.update(status="FIXED", errors=[],
                         install_url="%s/%s/%s" % (base, rel_out, quote(rel)))
        dst = os.path.join(out_dir, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "w", encoding="utf-8", newline="\n") as f:
            f.write(new_text)
        entry["path"] = "%s/%s" % (rel_out, rel)
        outcomes[slug] = entry["status"]
        problems.append(entry)

    # 按源统计：去重后一个条目的结果计入它的每一个来源
    labels = source_labels or {}
    source_stats = {}
    for m in index:
        for sid in m.get("sources", [m.get("source", "son")]):
            st = source_stats.setdefault(sid, {"label": labels.get(sid, sid), "total": 0,
                                               "ok": 0, "fixed": 0, "fail": 0,
                                               "templates": 0, "unknown": 0})
            st["total"] += 1
            oc = outcomes.get(m["slug"], "UNKNOWN")
            if oc == "OK":
                st["ok"] += 1
            elif oc == "FIXED":
                st["fixed"] += 1
            elif oc == "FAIL":
                st["fail"] += 1
            elif oc == "TEMPLATE":
                st["templates"] += 1
            else:
                st["unknown"] += 1

    # 清理已不需要的旧成品（问题被作者修好了 / 模块下线）
    keep_fixed = {e["slug"] + ".fixed.sgmodule" for e in problems if e["status"] == "FIXED"}
    keep_manual = {e["slug"] + ".sgmodule" for e in problems if e["status"] == "FAIL"}
    for fn in list(os.listdir(out_dir)) if os.path.isdir(out_dir) else []:
        fp = os.path.join(out_dir, fn)
        if os.path.isfile(fp) and fn.endswith(".sgmodule") and fn not in keep_fixed:
            os.remove(fp)
    nm = os.path.join(out_dir, "needs-manual")
    if os.path.isdir(nm):
        for fn in os.listdir(nm):
            if fn.endswith(".sgmodule") and fn not in keep_manual:
                os.remove(os.path.join(nm, fn))

    fixed = [e for e in problems if e["status"] == "FIXED"]
    fail = [e for e in problems if e["status"] == "FAIL"]

    L = []
    L.append("# 多源模块自动体检 & 修复索引")
    L.append("")
    L.append("最近检查：%s　｜　每天 09:40（北京时间）自动重跑，无需人工操作" % now)
    L.append("")
    L.append("- 全站模块：**%d**　体检有 ERROR：**%d**（自动修复 **%d** · 需人工 **%d**）" % (
        len(index), len(problems), len(fixed), len(fail)))
    L.append("- 模板模块：**%d**（含 ${env} 等占位符，需实例化后使用，不计入问题）" % len(templates))
    if source_stats:
        L.append("- 数据来源：" + "；".join(
            "%s %d 个（通过 %d · 已修复 %d · 需人工 %d）" % (
                v.get("label") or k, v["total"], v["ok"], v["fixed"], v["fail"])
            for k, v in sorted(source_stats.items())))
    if source_errors:
        L.append("- 本次跳过的源：" + "；".join(
            "%s（%s）" % (e["source"], e["error"]) for e in source_errors))
    L.append("- **没出现在下面表格里的模块 = 体检通过**，直接安装站里的原链接即可。")
    L.append("- 出现过的模块若以后被作者修好，会自动从这里消失。")
    L.append("")
    L.append("## 可直接安装的已修复模块（%d）" % len(fixed))
    L.append("")
    if fixed:
        L.append("| 模块 | 作者 | 修复内容 | 安装链接 |")
        L.append("|---|---|---|---|")
        for e in fixed:
            L.append("| %s (`%s`) | %s | %s | `%s` |" % (
                esc(e["name"]), e["slug"], esc(e["author"]),
                esc("；".join(e["changes"]))[:360], e["install_url"]))
    else:
        L.append("（当前没有需要修复的模块）")
    L.append("")
    L.append("## 自动修复搞不定、需人工（%d）" % len(fail))
    L.append("")
    if fail:
        L.append("| 模块 | 作者 | 未解决问题 | 文件 |")
        L.append("|---|---|---|---|")
        for e in fail:
            L.append("| %s (`%s`) | %s | %s | `%s` |" % (
                esc(e["name"]), e["slug"], esc(e["author"]),
                esc("；".join(e["errors"]))[:300], e["path"]))
    else:
        L.append("（无）")
    L.append("")
    L.append("## 说明")
    L.append("")
    L.append("- 安装：把链接复制到 Surge「模块」→ 右上角「+」→「从 URL 安装」。链接固定，自动修复更新后点「更新」即可。")
    L.append("- 这里只是静态体检（占位符 / 写死参数 / Loon·QuanX 残留等），不会执行模块里的脚本。")
    L.append("- 任意其他来源（GitHub 等）的模块仍需手动提交：新建 Issue 贴链接，或编辑 `sources.txt`。")
    L.append("- 想加整个仓库作为收录源：编辑 `sources.json`（GitHub 仓库源，自动列树抓取）。")
    L.append("")

    os.makedirs(out_dir, exist_ok=True)
    err_file = os.path.join(out_dir, "_last_error.txt")
    if os.path.exists(err_file):
        os.remove(err_file)
    with open(os.path.join(out_dir, "INDEX.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    # 自动补声明的参数默认值复核清单（默认值是推断的，需人工确认）
    review_path = os.path.join(out_dir, "review-args.md")
    if review_by_slug:
        RL = []
        RL.append("# 自动补声明参数复核清单")
        RL.append("")
        RL.append("最近检查：%s　｜　下面参数的默认值是自动推断的，装之前请人工确认一遍；确认无误后可以删掉这一行所在的条目。" % now)
        RL.append("")
        RL.append("| 模块 | 参数 | 推断默认值 | 推断依据 |")
        RL.append("|---|---|---|---|")
        for slug in sorted(review_by_slug):
            for r in review_by_slug[slug]:
                RL.append("| `%s` | `%s` | `%s` | %s |" % (
                    slug, r["name"], r["default"], esc(r["reason"])))
        RL.append("")
        with open(review_path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(RL) + "\n")
    elif os.path.exists(review_path):
        os.remove(review_path)
    with open(os.path.join(out_dir, "status.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"checked_at": now, "total": len(index), "ok": ok,
                   "modules": modules, "problems": problems,
                   "sources": source_stats, "source_errors": source_errors or []},
                  f, ensure_ascii=False, indent=1)
        f.write("\n")
    catalog = build_catalog(now, index, problems, ok, checked, extras=extras, templates=templates,
                            source_stats=source_stats)
    with open(os.path.join(out_dir, "catalog.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(catalog, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    return {
        "total": len(index), "ok": ok, "problems": len(problems),
        "fixed": len(fixed), "fail": len(fail), "unknown": catalog["unknown"],
        "templates": len(templates), "review": len(review_by_slug),
        "sources": source_stats,
    }


def main():
    ap = argparse.ArgumentParser(description="多源自动体检 + 自动修复")
    ap.add_argument("--index-url", default=INDEX_URL)
    ap.add_argument("--index-file", default=None,
                    help="son 索引本地文件（离线测试用；GitHub 源仍按 sources.json 实时拉取）")
    ap.add_argument("--sources", default=SOURCES_FILE, help="收录源配置文件（默认 sources.json）")
    ap.add_argument("--mods-dir", default="cache/mods")
    ap.add_argument("--meta-file", default="cache/meta.json")
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--out", default="fixed/auto")
    ap.add_argument("--base-url", default="https://raw.githubusercontent.com/PurrDuet/Smt/main")
    ap.add_argument("--extras", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "extras.json"))
    args = ap.parse_args()

    son_index = load_index(args.index_url, args.index_file)
    index, source_errors, listed = load_all_indexes(son_index, args.sources)
    print("sources: %d entries from %s" % (len(index), sorted(listed)))
    if source_errors:
        print("skipped sources:", source_errors)
    stats, errs = sync_mods(index, args.mods_dir, args.meta_file, refresh=args.refresh)
    print("sync:", stats, ("download errors: %d" % len(errs)) if errs else "")

    # GitHub 源条目按文件里的 #! 头补全名称/作者/描述/分类
    for m in index:
        if m.get("source") == "son":
            continue
        p = cache_path_for(args.mods_dir, m)
        try:
            with open(p, encoding="utf-8", errors="replace") as f:
                enrich_from_text(m, f.read())
        except FileNotFoundError:
            pass

    # 按内容 hash 去重（同内容多源只留一份，记下全部来源）。
    # 注意：expected（缓存保留集合）按去重前的全量 index 算——被合并掉的条目
    # 只是目录里不单列，它的缓存文件下次 sync 还要用，不能当成过期文件清掉。
    expected = {cache_path_for(args.mods_dir, m) for m in index}
    n_before = len(index)

    def _read(e):
        with open(cache_path_for(args.mods_dir, e), encoding="utf-8", errors="replace") as f:
            return f.read()

    index = dedupe_entries(index, _read)
    print("dedupe: %d -> %d entries" % (n_before, len(index)))

    # 清掉旧缓存（son 旧扁平位置 + 已下线模块）
    pruned = prune_cache(args.mods_dir, expected, listed)
    if pruned:
        print("pruned %d stale cache files" % len(pruned))

    configs = load_sources(args.sources)
    labels = {"son": "son.zhiaon.top", "extra": "手动收录"}
    for c in configs:
        labels[c["id"]] = c.get("label") or c["id"]

    extras = load_extras(args.extras)
    s = run(index, args.mods_dir, args.out, args.base_url, extras=extras,
            source_errors=source_errors, source_labels=labels)
    print("result:", s)


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001
        tb = traceback.format_exc()
        print(tb)
        out = "fixed/auto"
        if "--out" in sys.argv:
            try:
                out = sys.argv[sys.argv.index("--out") + 1]
            except Exception:  # noqa: BLE001
                pass
        try:
            os.makedirs(out, exist_ok=True)
            with open(os.path.join(out, "_last_error.txt"), "w", encoding="utf-8", newline="\n") as f:
                f.write(tb)
        except Exception:  # noqa: BLE001
            pass
        # 退出码改为 1，让 Actions 标红；site-watch.yml 的提交步骤已加
        # if: always()，_last_error.txt 仍能提交上去
        sys.exit(1)
