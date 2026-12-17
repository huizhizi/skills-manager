# lark-prd-workflow（飞书 PRD 输出工作流）

> 本文档沉淀 prd-writer 技能中调用飞书工具的完整操作流程与常见问题处理。

---

## 一、整体流程

```
Step 1-3  →  纯对话确认，无飞书调用
Step 4    →  lark-whiteboard：创建临时文档 → 插入空白画板 → 获取 board_token → 重绘写入画板
Step 5    →  纯对话确认，无飞书调用
Step 6    →  lark-doc：创建最终文档 → 写入内容（含所有 board_token 的 whiteboard 引用块） → 返回链接
```

> **board_token 的管理策略**：Step 4 阶段不创建正式 PRD 文档，而是创建一个临时小文档来生成和存放画板，获取 `board_token` 后该文档可废弃。最终所有画板在 Step 6 创建的正式 PRD 文档中以引用块形式插入。

## 失败与降级（优先于后续步骤）

- 进入飞书流程前先确认 `lark-cli` 可用、`lark-doc` / `lark-whiteboard` / `lark-shared` 已就绪且认证有效；任一缺失即判定飞书路径失败。
- 飞书流程任意步骤失败（创建文档、画板写入、内容追加、权限或网络错误等），**不做多轮重试**，立即停止飞书调用。
- 降级方式：按 `SKILL.md` Step 6 在本地写出完整 Markdown PRD 到 `output/v{version}/`，流程图恢复为 Mermaid 代码块，且必须遵循 `references/mermaid-style.md` 的语句顺序与样式规范，章节内容与飞书版完全一致。
- 交付时如实说明："飞书输出失败（原因），已降级为本地 PRD 文档：<路径>"。
- 已确认的 Step 1-5 内容在降级时全部沿用，不重新询问用户。

---

## 二、Step 4 — 画板重绘流程

### 2.1 前提条件

- 用户已确认 Step 4.1 的 Mermaid 图
- 已读取 `../lark-shared/SKILL.md`
- 已读取 `../lark-doc/references/lark-doc-whiteboard.md`

### 2.2 执行步骤

**Step 1：创建临时文档（用于获取画板）**

```bash
lark-cli docs +create \
  --api-version v2 \
  --title "PRD流程图-临时" \
  --as user
```

响应中 `data.document.document_id` 即 `doc_token`，用于后续插入空白画板。

> 该文档仅作为画板容器，Step 6 正式 PRD 创建后，可忽略此临时文档。

**Step 2：插入空白画板，获取 board_token**

```bash
lark-cli docs +update \
  --api-version v2 \
  --doc <上一步的doc_token> \
  --command append \
  --content '<whiteboard type="blank"></whiteboard>' \
  --as user
```

从响应 `data.document.new_blocks[]` 中，取 `block_type == "whiteboard"` 的 `block_token`，即为 `board_token`。

**Step 3：重绘并写入画板（SVG 路径）**

按 `lark-whiteboard/SKILL.md` 的 `routes/svg.md` 路径执行：

1. 准备 SVG 产物文件（如 `diagram.svg`）
2. dry-run 探测：
```bash
npx -y @larksuite/whiteboard-cli@^0.2.11 \
  -i <diagram.svg> --to openapi --format json \
  | lark-cli whiteboard +update \
    --whiteboard-token <board_token> \
    --source - --input_format raw \
    --idempotent-token "<10+字符唯一串>" \
    --overwrite --dry-run --as user
```
3. 用户确认后执行写入（去掉 `--dry-run`）

**Step 4：保存 board_token**

将 Step 4 中所有生成的 `board_token` 保存到 Step 6 的写入上下文，每个流程图对应一个独立的 `board_token`。

> ⚠️ 该临时文档与 Step 6 的正式 PRD 文档是**两个不同的文档**，`board_token` 来自 Step 4，Step 6 的正式文档中以引用块形式插入即可。

---

## 三、Step 6 — 创建飞书文档并写入内容

### 3.1 创建正式 PRD 文档

```bash
lark-cli docs +create \
  --api-version v2 \
  --title "<项目名称>-PRD_v<版本号>" \
  --as user
```

响应中 `data.document.document_id` 即正式 PRD 的 `doc_token`。

> 不指定 `--parent-token` 或 `--parent-position`，文档直接创建在个人空间根目录。

### 3.2 写入内容

- 使用 `docs +update --api-version v2 --command append` 分段追加内容
- 使用 XML 格式（`--doc-format xml`）
- 文档结构按 `references/prd-template.md` 的结构顺序
- 流程图位置插入 `<whiteboard token="<board_token>" />` XML 引用块，**不要**用 Mermaid 代码块
- 每个 `whiteboard` 块的 `token` 值来自 Step 4.3 中保存的 `board_token`

> **画板引用的 XML 格式**（放在对应章节的插入位置）：
> ```xml
> <whiteboard token="wbcnXXXXXXXX" />
> ```

### 3.3 返回文档链接

文档写入完成后，返回文档链接，格式：
```
飞书文档：https://xxx.feishu.cn/docx/<doc_token>
```

---

## 四、board_token 与 doc_token 的对应关系

| Token | 含义 | 所在文档 | 用途 |
|-------|------|---------|------|
| `board_token`（block_token） | 画板资源标识 | Step 4 临时文档 | Step 6 以引用块形式插入正式 PRD |
| `doc_token`（Step 4 临时文档） | 临时容器文档 ID | Step 4 临时文档 | 仅用于获取 board_token，Step 6 可忽略 |
| `doc_token`（Step 6 正式文档） | PRD 文档 ID | Step 6 正式文档 | 构建文档 URL、写入内容 |

> **核心区别**：`board_token` 是**画板资源**的 token，`doc_token` 是**文档**的 token。两者不要混淆。
>
> 画板作为资源，可以被多个文档引用（类似插入图片），同一个 `board_token` 可以引用插入到多个文档中。

---

## 五、常见问题处理

### Q1：whiteboard-cli 生成产物失败

**表现**：`--to openapi` 报错或空文件

**处理**：
1. 检查 SVG 文件语法是否正确
2. 尝试加 `--check` 检查语法错误
3. 若持续失败，切换为 `routes/dsl.md` 路径从零重绘，不逐行修补

### Q2：画板写入后文档里显示空白

**表现**：文档中 `<whiteboard token="..." />` 块显示为空

**处理**：
1. 确认 `board_token` 来自 Step 2（插入空白画板后获取），不是新创建的
2. 确认画板已成功写入（`whiteboard +update` 返回 success）
3. 用 `whiteboard +query --output_as image` 导出确认画板内容不为空

### Q3：docs +create 报权限错误

**表现**：返回 `permission denied`

**处理**：
1. 确认已读取 `lark-shared/SKILL.md` 并完成 `--as user` 认证
2. 改用根目录创建（不指定 `--folder` / `--parent-position`），排除文件夹权限问题

### Q4：文档写入后流程图位置不对

**表现**：流程图出现在文档末尾或其他错误位置

**处理**：
1. 使用 `docs +update --command block_insert_after` 精确定位插入位置
2. 按文档结构顺序，从文档顶部向下依次写入，不要用 `append` 一次性写入全部
3. 每个章节占一个 `append` 调用，确认返回成功后再写下一个

---

## 六、工具调用速查

| 场景 | 命令 |
|------|------|
| 创建临时文档（Step 4 容器） | `lark-cli docs +create --api-version v2 --title "PRD流程图-临时" --as user` |
| 插入空白画板，获取 board_token | `lark-cli docs +update --api-version v2 --doc <doc_token> --command append --content '<whiteboard type="blank"></whiteboard>' --as user` |
| dry-run 探测 | `npx -y @larksuite/whiteboard-cli@^0.2.11 -i <svg> --to openapi --format json \| lark-cli whiteboard +update --whiteboard-token <board_token> --source - --input_format raw --idempotent-token "<token>" --overwrite --dry-run --as user` |
| 正式写入画板 | `npx -y @larksuite/whiteboard-cli@^0.2.11 -i <svg> --to openapi --format json \| lark-cli whiteboard +update --whiteboard-token <board_token> --source - --input_format raw --idempotent-token "<token>" --overwrite --as user` |
| 创建正式 PRD 文档 | `lark-cli docs +create --api-version v2 --title "<项目>-PRD_v<版本>" --as user` |
| 写入文档内容（追加） | `lark-cli docs +update --api-version v2 --doc <doc_token> --command append --doc-format xml --content '<xml>...' --as user` |
| 在指定位置插入内容 | `lark-cli docs +update --api-version v2 --doc <doc_token> --command block_insert_after --block-id <block_id> --doc-format xml --content '<xml>...' --as user` |