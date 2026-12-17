#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_report.py —— 读取扁平笔记 JSON,计算盲区指标并生成自包含 HTML 周报。

用法:
    python scripts/build_report.py --notes output/notes.json --config config.json \
        --out output/tech_weekly_YYYY-Www.html --summary output/summary.json

notes.json: JSON 数组,每项为扁平笔记 dict。同时兼容资料库原始记录
(字段值为 {"text":...}/{"select":...}/{"multi_select":[...]}/{"date":...})。

失败时 stdout 输出 {"error":"..."} 并退出。成功 stdout 输出摘要 JSON。
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

_SELF = Path(__file__).resolve().parent
if str(_SELF) not in sys.path:
    sys.path.insert(0, str(_SELF))

from lib import metrics  # noqa: E402
from lib.report_template import generate_html  # noqa: E402


def fail(msg: str) -> None:
    print(json.dumps({"error": msg}, ensure_ascii=False))
    sys.exit(0)


def unwrap(v):
    """把资料库 FieldValue 转为普通值。"""
    if isinstance(v, dict):
        for key in ("text", "select", "date", "number", "url", "email", "phone_number"):
            if key in v:
                return v[key]
        if "multi_select" in v:
            return v["multi_select"]
        return v
    return v


def flatten(rec: dict) -> dict:
    """资料库记录 -> 扁平笔记 dict。"""
    out = {}
    for k, v in rec.items():
        if k in ("_id", "id", "record_id", "recordId"):
            out["id"] = v
            continue
        out[k] = unwrap(v)
    mapping = {
        "问题": "question", "答案": "answer", "分类": "category", "标签": "tags",
        "记录时间": "recorded_at", "状态": "status", "状态更新时间": "status_updated_at",
        "分类来源": "分类来源", "来源上下文": "source", "备注": "note",
    }
    flat = {}
    for zh, en in mapping.items():
        if zh in out:
            flat[en] = out[zh]
        elif en in out:
            flat[en] = out[en]
    flat.setdefault("category", "其他")
    flat.setdefault("status", "待复习")
    flat.setdefault("tags", [])
    flat.setdefault("question", "")
    flat.setdefault("answer", "")
    return flat


def iso_week(d: date) -> str:
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def main() -> None:
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument("--notes", required=True)
    p.add_argument("--config", default="")
    p.add_argument("--out", required=True)
    p.add_argument("--summary", default="")
    p.add_argument("--week", default="")
    try:
        args, _ = p.parse_known_args()
    except SystemExit:
        fail("参数解析失败")

    notes_path = Path(args.notes)
    if not notes_path.exists():
        fail(f"笔记文件不存在: {notes_path}")
    try:
        raw = json.loads(notes_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        fail(f"读取笔记失败: {e}")
    if isinstance(raw, dict):
        raw = raw.get("results", [])
    if not isinstance(raw, list):
        fail("笔记必须是 JSON 数组")

    notes = [flatten(r) for r in raw if isinstance(r, dict)]

    config = {}
    if args.config:
        cfg = Path(args.config)
        if cfg.exists():
            try:
                config = json.loads(cfg.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                config = {}

    week = args.week.strip() or iso_week(date.today())
    result = metrics.compute(notes, config)

    try:
        html = generate_html(result, week)
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
    except Exception as e:
        fail(f"生成 HTML 失败: {e}")

    summary = {
        "week": week,
        "total": result["total"],
        "this_week": result["this_week"],
        "pending": result["pending"],
        "mastered": result["mastered"],
        "doubt": result["doubt"],
        "blind_count": result["blind_count"],
        "low_sample": result["low_sample"],
        "html_path": str(Path(args.out).resolve()),
        "report_link": "",
    }
    if args.summary:
        try:
            sp = Path(args.summary)
            sp.parent.mkdir(parents=True, exist_ok=True)
            sp.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError:
            pass
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
