---
name: tech-qa-review
description: 主动记录技术问答并按周生成复习与盲区分析报告。当用户问完技术问题后说记录、记一下、存笔记、tech-note,或说生成技术周报、技术复习报告、盲区分析、改分类、改标签、标记已掌握时使用。把当前会话内的技术问答收敛为结构化笔记存入 WorkBuddy 资料库,自动分类打标签且可随时修改,并汇总为 HTML 报告。
agent_created: true
metadata:
  type: workflow
  version: "1.0.0"
  category: productivity
  tags: [notes, weekly-review, knowledge-base, blind-spot]
  examples:
    - "记录"
    - "把刚才这个问题记一下"
    - "生成这周的技术周报"
    - "把这条改成前端分类"
---

# 技术问答沉淀与周报复习

## 概述

把用户主动要求记录的技术问答,沉淀为 WorkBuddy 资料库中的结构化笔记(唯一数据源),并按周生成复习与盲区分析 HTML 报告。周报由 automation 每周一 09:00 自动触发,也可随时手动生成。

## 硬约束(必须遵守)

1. **只在用户明确说触发词时才记录**,绝不自动收录对话。
2. 记录范围 = **当前会话内**用户指定技术话题的全部轮次(支持多轮收敛);**禁止调用 conversation_search**,禁止跨会话挖历史对话。当前会话上下文天然可见,不属于"历史对话"。
3. 云端唯一:笔记与报告只存 WorkBuddy 资料库,不写本地第二份笔记。
4. 分类由技能初判、用户可改;用户改了就以用户为准。
5. token 不落地、不写文件、不回显;ID 只写 config.json。
6. 不调用 `publish_page.py`(用户没要求公开发布)。

## 触发词路由

| 用户说法 | 工作流 |
| --- | --- |
| 记录 / 记一下 / 存笔记 / tech-note | 工作流 A |
| 生成技术周报 / 技术复习报告 / 盲区分析 | 工作流 B |
| 改分类 / 改标签 / 标记已掌握 / 存疑 | 工作流 C |

---

## 首次初始化(一次性)

1. 读 `references/library-wiring.md`,严格按其鉴权铁序执行。
2. 检查技能根目录 `config.json` 是否存在且含 `database_id`、`root_node_id`、`space_id`。
3. 不存在时:
   - 用 `doc/create_doc.py --title "技术沉淀"` 建目录 doc,记下 nodeId 与 spaceId
   - 用 `assets/db_schema.json`(顶层补 space_id/parent_id)经 `create_database.py --schema` 建数据表,记下 database_id
   - 把三项写入 `config.json`(不写 token)
   - 注意:`db_schema.json` 的 multi_select 字段 options 不能为空,必须预置选项,否则报 code=11607
4. 若 config 指向的节点已不存在,重建并回写,不中断任务。

---

## 工作流 A:记录一条问答(支持多轮收敛)

1. **确定范围**:当前会话内该技术话题从提出到结论的全部轮次,不是只取前一轮。技术问题常需多轮讨论才收敛,触发"记录"时回顾当前会话,识别完整讨论。若会话内涉及多个独立技术话题,列出候选让用户选记哪个,或按用户指定("记录刚才关于 XX 的")定位。当前上下文无技术问答时,用 AskUserQuestion 请用户粘贴,不猜不检索。

2. **抽取**:
   - **问题** = 用户最初提出的核心诉求,合并中途追问要点(不改写原意)
   - **答案** = 多轮讨论后的最终结论,保留关键步骤/命令/代码,以及中途踩坑与修正过程(≤2000 字)
   - 参考 `references/classification.md` 选 1 个一级分类 + 1~5 个标签,词典没有就新建标签
   - 状态=待复习、分类来源=自动、记录时间/状态更新时间=当前时间

3. **查重**:写入前用 `query_database_record.py` 按问题关键词查近期记录,问题相似度高的展示候选,问用户"新增/更新/取消"。

4. **构造 payload**:把抽取结果写成 JSON(stdin 传入),运行:

```bash
printf '%s' '{"question":"...","answer":"...","category":"后端","tags":["Python","异步"],"context":"工作区名或主题短语"}' \
  | python "C:/Users/user/.workbuddy/skills/tech-qa-review/scripts/prepare_note.py" \
      --config "C:/Users/user/.workbuddy/skills/tech-qa-review/config.json"
```
stdout 为写入用的 PropertyValue JSON(已含时间、状态、分类来源)。

5. **写入资料库**:按 `references/library-wiring.md` 判定 mode、必要时换票,再:

```bash
printf '%s\n%s' "<token>" '{"database_id":"<从config读取>","records":[<上一步JSON>}]' \
  | python "<library>/database/batch_add_database_records.py" --token-stdin --stdin
```
sandbox 模式不传 token 首行、不加 `--token-stdin`。

6. **回执**:只回「已记录:<问题摘要>｜分类:X｜标签:A/B｜<资料库链接>」。不输出 token、database_id 等内部信息。

---

## 工作流 B:生成每周报告

1. **拉取笔记**:`query_database_record.py --page-size 100`,按 stdout 的 `has_more`/`next_cursor` 翻页(下一页用 `--start-cursor` 传入),合并 `results[]`,把每条记录转成扁平 dict 写入 `output/notes.json`。字段取值:text/select/date → 字符串,multi_select → 字符串数组。

2. **生成 HTML**:

```bash
python "C:/Users/user/.workbuddy/skills/tech-qa-review/scripts/build_report.py" \
  --notes  "C:/Users/user/.workbuddy/skills/tech-qa-review/output/notes.json" \
  --config "C:/Users/user/.workbuddy/skills/tech-qa-review/config.json" \
  --out    "C:/Users/user/.workbuddy/skills/tech-qa-review/output/tech_weekly_YYYY-Www.html" \
  --summary "C:/Users/user/.workbuddy/skills/tech-qa-review/output/summary.json"
```
周次用 ISO 周。报告章节与盲区口径见 `scripts/lib/metrics.py` 注释,不要在报告里编造结论。

3. **上传资料库**:

```bash
printf '%s' "<token>" | python "<library>/page/import_html.py" --token-stdin \
  "<out_html路径>" --parent-id "<root_node_id>" --space-id "<space_id>" \
  --file-name "技术周报_YYYY-Www.html"
```
解析 stdout 的 `KS_IMPORT_OK <JSON>` 取 url。同周重跑加 `--node-block-id` 覆盖旧节点。

4. **回执**:本周新增 N / 累计 M / 待复习 K / 盲区 D / 报告链接。周报生成本身不自动改笔记状态(否则未复习时长指标失真)。

---

## 工作流 C:调整分类/标签/状态

1. 按用户给出的关键词用 `query_database_record.py` 定位记录;多条则展示候选让用户选。
2. 用 `batch_update_database_records.py` 增量更新目标字段(只传要改的字段)。
3. 改了分类或标签时,同时把"分类来源"设为"人工"(这样报告不再提示分类可能不准)。
4. 用户也可直接在资料库表格界面改,两条路径等价。

---

## 鉴权与脚本调用

**任何资料库网络脚本前,必须先读 `references/library-wiring.md` 并严格执行鉴权铁序。** 摘要:先跑 `runtime_context.py`,`mode=sandbox` 不传 token;`mode=client` 时先 ToolSearch 精确查 `connect_open_platform`,再 DeferExecuteTool 调用 `{"skill_id":"library"}`,token 从 stdin 首行传入并带 `--token-stdin`。换票最多 1 次,失败即停。

## 错误处理

| 情况 | 处理 |
| --- | --- |
| 资料库鉴权失败 | 按铁序换票最多 1 次,仍失败即停;不搜其它凭证、不写本地双份、不回显 token |
| 脚本 stdout 为 `{"error":...}` | 读 `library/error_handling.md` 错误码行动表,只执行一条动作;参数错误修正后最多重试 1 次 |
| 报告样本不足(N<3) | 仍生成报告,跳过相似度聚类/标签盲区,标注"样本不足,仅供参考",不编造结论 |
| config 指向节点不存在 | 重建目录 doc 与数据表,回写 config,不中断 |
| 当前会话无技术问答 | AskUserQuestion 请用户粘贴,不猜不检索 |

## 文件清单

- `scripts/prepare_note.py` — 校验抽取结果并输出 PropertyValue JSON
- `scripts/build_report.py` — 读笔记算指标并生成 HTML + summary.json
- `scripts/lib/metrics.py` — 盲区与统计纯函数
- `scripts/lib/report_template.py` — 自包含 HTML 模板(内联 CSS/JS,零外链)
- `references/library-wiring.md` — 资料库脚本路径、鉴权、命令模板
- `references/classification.md` — 分类体系与标签词典
- `assets/db_schema.json` — 建表 schema
- `assets/config.example.json` — config 模板
- `output/` — 中间产物(notes.json/*.html/summary.json),不上传
