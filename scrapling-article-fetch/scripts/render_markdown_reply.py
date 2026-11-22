#!/usr/bin/env python3
import json
import sys
from pathlib import Path


def render_reply(title: str, src_url: str, markdown: str) -> str:
    body = markdown.strip()
    return (
        "```markdown\n"
        f"# {title}\n\n"
        f"原文链接：{src_url}\n\n"
        f"{body}\n"
        "```"
    )


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 3:
        print("usage: render_markdown_reply.py <article_json> <src_url>", file=sys.stderr)
        return 2
    json_path, src_url = sys.argv[1:3]
    data = json.loads(Path(json_path).read_text(encoding="utf-8"))
    title = (data.get("title") or "").strip()
    markdown = (data.get("markdown") or "").strip()
    if not title:
        print("no title found in json", file=sys.stderr)
        return 2
    if not markdown:
        print("no markdown found in json", file=sys.stderr)
        return 2
    print(render_reply(title, src_url, markdown))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
