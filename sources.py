#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""多源收录：son.zhiaon.top 之外的 GitHub 仓库源。

- 每个 GitHub 仓库源：Trees API 一次列出全部 .sgmodule，再按 raw.githubusercontent.com 下载单个文件
- API 只用来列树（每源每轮 1 次请求）；文件下载不走 API，不计入限流
- 有 GITHUB_TOKEN 时用它（每小时 5000 次），没有时降级未认证（每小时 60 次）；
  限流耗尽时明确报错，不静默跳过该源
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import urllib.error
import urllib.request

UA = {"User-Agent": "smt-multi-source/1.0", "Accept": "application/vnd.github+json"}


def load_sources(path: str):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data.get("sources") or []


def github_token() -> str:
    return os.environ.get("GITHUB_TOKEN") or ""


def github_api_get(url: str, token: str = ""):
    headers = dict(UA)
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, headers=headers)
    # 注意：不要用 ProxyHandler({}) 强行直连——沙箱出口走代理，直连会被拦；
    # Actions runner 上没有代理环境变量，urlopen 默认就是直连，两边都通。
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:300]
        remaining = e.headers.get("X-RateLimit-Remaining")
        reset = e.headers.get("X-RateLimit-Reset")
        if e.code == 403 and remaining == "0":
            raise RuntimeError(
                "GitHub API 限流已用完（未认证每小时 60 次，有 GITHUB_TOKEN 每小时 5000 次）；"
                "限流重置时间戳 %s，设置 GITHUB_TOKEN 后重试" % (reset or "?"))
        if e.code == 404:
            raise RuntimeError("GitHub 仓库不存在或无权访问: %s" % url)
        raise RuntimeError("GitHub API 请求失败 HTTP %s: %s" % (e.code, body))


def list_github_modules(source: dict, token: str = ""):
    """返回 [{path, sha}]：该源配置目录下的全部 .sgmodule 文件。"""
    owner, repo = source["owner"], source["repo"]
    branch = source.get("branch") or "main"
    url = "https://api.github.com/repos/%s/%s/git/trees/%s?recursive=1" % (owner, repo, branch)
    data = github_api_get(url, token)
    if data.get("truncated"):
        raise RuntimeError("仓库 %s/%s 文件树被截断（recursive=1 上限），需改用分目录列取" % (owner, repo))
    dirs = source.get("dirs") or [""]
    out = []
    for item in data.get("tree") or []:
        if item.get("type") != "blob":
            continue
        path = item.get("path") or ""
        if not path.endswith(".sgmodule"):
            continue
        if not _under_dirs(path, dirs):
            continue
        out.append({"path": path, "sha": item.get("sha") or ""})
    return out


def _under_dirs(path: str, dirs) -> bool:
    for d in dirs:
        d = (d or "").strip("/")
        if not d:
            return True
        if path == d or path.startswith(d + "/"):
            return True
    return False


def slug_for(source_id: str, rel_path: str) -> str:
    """源内相对路径 -> 全局唯一 slug（源前缀 + 路径，斜杠换成双下划线）。"""
    base = rel_path.replace("\\", "/")
    if base.endswith(".sgmodule"):
        base = base[:-len(".sgmodule")]
    return source_id + "__" + base.replace("/", "__")


def raw_url_for(source: dict, path: str) -> str:
    return "https://raw.githubusercontent.com/%s/%s/%s/%s" % (
        source["owner"], source["repo"], source.get("branch") or "main", path)


def github_entries(source: dict, items):
    """Trees API 的文件列表 -> 扫描用的 index 条目。

    name/author/desc/category 先填占位值（路径/配置默认值），下载后由
    enrich_from_text() 按文件里的 #! 头补全。
    """
    entries = []
    for it in items:
        path = it["path"]
        # 相对路径：去掉配置目录前缀
        rel = path
        for d in source.get("dirs") or [""]:
            d = (d or "").strip("/")
            if d and path.startswith(d + "/"):
                rel = path[len(d) + 1:]
                break
        parent = "/".join(rel.split("/")[:-1])
        category = parent.split("/")[-1] if parent else (source.get("label") or source["id"])
        base = rel.rsplit("/", 1)[-1][:-len(".sgmodule")]
        entries.append({
            "slug": slug_for(source["id"], rel),
            "name": base,
            "author": source.get("author_default") or "",
            "category": {"name": category},
            "tags": [source.get("label") or source["id"]],
            "description": "",
            "rawUrl": raw_url_for(source, path),
            "sig": it.get("sha") or "",
            "source": source["id"],
            "source_label": source.get("label") or source["id"],
            "repo_path": path,
        })
    return entries


_HEADER_RE = re.compile(r"(?m)^#!([A-Za-z][A-Za-z0-9_-]*)[ \t]*=[ \t]*(.*)$")


def parse_headers(text: str) -> dict:
    out = {}
    for m in _HEADER_RE.finditer(text or ""):
        key = m.group(1).strip().lower()
        if key not in out:
            out[key] = m.group(2).strip()
    return out


def enrich_from_text(entry: dict, text: str) -> dict:
    """按文件里的 #! 头补全 name/author/desc/category/tags。"""
    h = parse_headers(text)
    if h.get("name"):
        entry["name"] = h["name"]
    if h.get("author"):
        entry["author"] = h["author"]
    desc = h.get("desc") or h.get("description") or ""
    if desc:
        entry["description"] = desc
    if h.get("category"):
        entry["category"] = {"name": h["category"]}
    tags = []
    if h.get("tag"):
        tags = [t.strip() for t in h["tag"].split(",") if t.strip()]
    if tags:
        entry["tags"] = tags[:8]
    return entry


def content_sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()


def dedupe_entries(entries, read_text):
    """按文件内容 hash 去重：内容完全相同的只留一份（记下它来自哪些源）；
    同名但内容不同的，两份都保留（slug 带源前缀，天然区分）。

    read_text(entry) 返回文件内容；文件读不到的条目不参与去重判定，
    原样保留（run() 里会记为 UNKNOWN）。返回去重后的条目列表。
    """
    groups = {}   # sha -> 主条目
    merged = set()  # 被合并掉的 slug
    for e in entries:
        try:
            text = read_text(e)
        except Exception:  # noqa: BLE001
            continue
        key = content_sha(text)
        if key in groups:
            g = groups[key]
            if e["source"] not in g["sources"]:
                g["sources"].append(e["source"])
                g["source_urls"].append(e["rawUrl"])
                g["source_labels"].append(e.get("source_label") or e["source"])
            merged.add(e["slug"])
        else:
            e["sources"] = [e["source"]]
            e["source_urls"] = [e["rawUrl"]]
            e["source_labels"] = [e.get("source_label") or e["source"]]
            groups[key] = e
    deduped = list(groups.values())
    grouped_slugs = {e["slug"] for e in deduped} | merged
    for e in entries:
        if e["slug"] not in grouped_slugs:
            e.setdefault("sources", [e["source"]])
            e.setdefault("source_urls", [e["rawUrl"]])
            e.setdefault("source_labels", [e.get("source_label") or e["source"]])
            deduped.append(e)
    return deduped
