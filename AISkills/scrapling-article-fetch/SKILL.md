---
name: scrapling-article-fetch
description: 使用 Scrapling + html2text 从 URL 抓取可读正文（含图片），按优先级选择器提取并按字符数截断，以 Markdown 代码块返回标题、原文链接与完整正文。适用于用户发送文章/博客/新闻链接（尤其是微信公众号 mp.weixin.qq.com）并希望快速获取正文内容的场景。
---

将文章正文抓取为 Markdown，并以固定格式的代码块直接返回给用户。

## 前提条件

1. Python 3.10+。
2. 运行环境满足以下其一：
   - 推荐：已安装 `uv`
   - 备选：可用的 `venv + pip`
3. 机器可访问目标 URL。

## 环境检查（必须先做）

在真正抓取前，先检查当前环境是否具备 Python。不要假设系统一定有 `python` 别名；统一先跑 wrapper：

```bash
bash ~/.claude/skills/scrapling-article-fetch/scripts/run_pipeline.sh
```

这个 wrapper 会自动探测真实可用的解释器（依次尝试 `python3` / `python` / `py`），并跳过 Windows 商店占位 stub 这类“有命令但一运行就失败”的假 Python，避免误判。

执行规则：
- 若 `python_ok=true`：继续执行抓取。
- 若没有 Python 或版本低于 3.10：先提醒用户安装，或在征得用户同意后再帮装；不要直接跳过检查硬跑。
- 若没有 `uv` 但有可用 Python：可以继续，只是改用 `venv + pip` 方案。

## 执行命令（抓取）

在受管控 Python 环境中，优先使用 `uv`：

```bash
uv run --with 'scrapling[fetchers]' --with html2text python ~/.claude/skills/scrapling-article-fetch/scripts/scrapling_fetch.py <url> [max_chars] [--json]
```

默认 `max_chars=30000`。带 `--json` 时输出 `{title, cover_url, markdown}` 的 JSON，一次拿到标题和正文。

## 抓取规则

脚本必须按以下逻辑执行：

1. 使用 `Fetcher.get()` 拉取页面 HTML。
2. 如果域名是微信公众号（`mp.weixin.qq.com`），优先尝试：
   - `#js_content`
   - `.rich_media_content`
   - `.rich_media_area_primary`
3. 再尝试通用选择器：
   - `article`
   - `main`
   - `.post-content`
   - `[class*="body"]`
4. 用 `html2text` 转为 Markdown。
5. 默认保留链接和图片。
6. 清理常见微信尾部噪音（扫码提示、授权弹窗等文案）。
7. 按 `max_chars` 截断。
8. 若未命中正文容器，回退为整页 HTML 转换结果。

## 交付流程（必须执行）

抓取完成后，将结果以固定格式的 Markdown 代码块直接回复给用户，不需要额外确认：

1. 先检查运行环境（见上文）；缺 Python 时提醒用户安装，或在征得用户同意后再帮装。
2. 运行抓取脚本，把 `--json` 输出保存为文件，一次拿到标题和正文：

```bash
uv run --with 'scrapling[fetchers]' --with html2text python ~/.claude/skills/scrapling-article-fetch/scripts/scrapling_fetch.py <url> --json > article.json
```

3. 用渲染脚本生成固定格式的回复（标题取自 JSON 的 `title` 字段，不要自己拼标题）：

```bash
python3 ~/.claude/skills/scrapling-article-fetch/scripts/render_markdown_reply.py article.json <url>
```

如果当前机器没有 `python3` 但有 `python`，则改用 `python`；实际执行时优先复用前面 wrapper 已选出的解释器，不要手写死。

输出格式固定为：

````markdown
```markdown
# <文章标题>

原文链接：<url>

<完整 Markdown 正文>
```
````

4. 交付内容至少包含：
   - 原文链接
   - 标题
   - 完整正文（含图片）

## 备注

- 如果页面高度依赖 JS 导致抓取为空，后续可切换 DynamicFetcher 变体。
- 输出格式保持稳定，便于与原文逐段对照验收。
- 本技能只做正文提取，不写入任何在线文档。
