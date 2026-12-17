#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
prepare_note.py —— 把 Agent 抽取的问答校验并转换为资料库 PropertyValue JSON。

用法(stdin 传抽取结果):
    printf '%s' '{"question":"...","answer":"...","category":"后端","tags":["Python","异步"],"context":"..."}' \
      | python scripts/prepare_note.py --config config.json

stdout: 写入用的 PropertyValue map,形如
    {"问题":{"text":"..."},"答案":{"text":"..."},"分类":{"select":"后端"}, ...}
失败时 stdout 输出 {"error":"..."} 并退出。
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime


VALID_CATEGORIES = ["前端", "后端", "数据/AI", "运维/部署", "工具/效率", "算法/基础", "其他"]
ALIASES = {
    "数据·AI": "数据/AI", "数据AI": "数据/AI", "运维·部署": "运维/部署",
    "工具·效率": "工具/效率", "算法·基础": "算法/基础",
}


def error(msg: str) -> None:
    print(json.dumps({"error": msg}, ensure_ascii=False))
    sys.exit(0)


def main() -> None:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--config", default="")
    try:
        args, _ = parser.parse_known_args()
    except SystemExit:
        error("参数解析失败")

    raw = sys.stdin.read()
    if not raw or not raw.strip():
        error("stdin 为空")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        error("stdin 不是合法 JSON")
    if not isinstance(data, dict):
        error("输入必须是 JSON 对象")

    question = str(data.get("question", "")).strip()
    answer = str(data.get("answer", "")).strip()
    if not question:
        error("问题不能为空")
    if not answer:
        error("答案不能为空")

    category = str(data.get("category", "其他")).strip()
    category = ALIASES.get(category, category)
    if category not in VALID_CATEGORIES:
        category = "其他"

    tags = data.get("tags", [])
    if not isinstance(tags, list):
        tags = []
    tags = [str(t).strip() for t in tags if str(t).strip()][:5]

    context = str(data.get("context", "")).strip()
    note = str(data.get("note", "")).strip()

    now = datetime.now().astimezone()
    ts = now.isoformat()
    date_only = now.strftime("%Y-%m-%d")

    payload = {
        "问题": {"text": question},
        "答案": {"text": answer},
        "分类": {"select": category},
        "标签": {"multi_select": tags},
        "记录时间": {"date": ts},
        "状态": {"select": "待复习"},
        "状态更新时间": {"date": date_only},
        "分类来源": {"select": "自动"},
        "来源上下文": {"text": context},
        "备注": {"text": note},
    }
    print(json.dumps(payload, ensure_ascii=False))


if __name__ == "__main__":
    main()
