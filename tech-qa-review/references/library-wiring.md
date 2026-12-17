# 资料库接线参考(tech-qa-review)

本文件是调用 WorkBuddy 资料库脚本的唯一权威说明。任何网络脚本前先读本文件。

## 路径常量

```
LIB = C:/Users/user/.workbuddy/plugins/marketplaces/workbuddy-builtin/skills/library
SKILL = C:/Users/user/.workbuddy/skills/tech-qa-review
```

关键脚本:
- 运行模式判定:`LIB/runtime_context.py`
- 建目录 doc:`LIB/doc/create_doc.py`
- 建数据表:`LIB/database/create_database.py`
- 查记录:`LIB/database/query_database_record.py`
- 写入记录:`LIB/database/batch_add_database_records.py`
- 更新记录:`LIB/database/batch_update_database_records.py`
- 删除记录:`LIB/database/batch_delete_database_records.py`
- 上传 HTML:`LIB/page/import_html.py`
- 错误码表:`LIB/error_handling.md`

## 鉴权铁序(必须严格执行)

1. 先判运行模式:
```bash
python "<LIB>/runtime_context.py"
```
   - 输出 `mode=sandbox`:**不调** `connect_open_platform`、不传 token,直接执行脚本(不加 `--token-stdin`)。
   - 输出 `mode=client`:按下面第 2 步换票。

2. client 模式换票(每次网络命令前都要重新取 token,不跨进程复用):
   - 先用 ToolSearch 精确查询:`{"tool_names":["connect_open_platform"]}`
   - 再用 DeferExecuteTool 调用:`{"toolName":"connect_open_platform","params":{"skill_id":"library"}}`
   - 拿到 `authenticated=true` 且非空 `token` 后,把 token 从 stdin 首行传给脚本,同时带 `--token-stdin`:
```bash
printf '%s' "<token>" | python "<LIB>/xxx.py" --token-stdin [args]
```
   - 需要同时传 payload 时(token 首行 + JSON 次行):
```bash
printf '%s\n%s' "<token>" '<JSON>' | python "<LIB>/xxx.py" --token-stdin --stdin
```

**禁止**:通过 Bash/cbc/Python/space_api.py 调用 `connect_open_platform`;在环境变量、本地文件、凭证目录、进程中搜索或探测 token;用空值或伪造值调 `--token-stdin`。ToolSearch 未找到工具或换票失败时立即停止,不改走其它凭证路径。

正确换票最多 1 次,仍失败即停。

## 命令模板

### 建目录 doc
```bash
python "<LIB>/doc/create_doc.py" --title "技术沉淀" --content "技术问答沉淀与周报的目录页"
# stdout: KS_DOC_CREATE\t<node_id>\t<kind>\t<url>\t...
```
记下 node_id(root_node_id)。再用 `space_api.py space.workspace.node-info --node-id <node_id>` 取 `data.node.spaceId`。

### 建数据表
schema 文件 `assets/db_schema.json`,顶层补 `space_id` / `parent_id` 后用 --stdin:
```bash
python -c "import json;d=json.load(open('<SKILL>/assets/db_schema.json',encoding='utf-8'));d['space_id']='<spaceId>';d['parent_id']='<root_node_id>';print(json.dumps(d,ensure_ascii=False))" \
  | python "<LIB>/database/create_database.py" --stdin
# client 模式需 token 首行:printf '%s\n%s' "<token>" '<schema JSON>' | ... --token-stdin --stdin
# stdout: {"database_id":"...","space_id":"...","properties":[...]}
```
注意:`create_database.py` 没有 `--space-id`/`--parent-id` 参数,只能靠 schema JSON 顶层字段;multi_select 的 options 不能为空,必须预置选项(否则 code=11607)。

### 查记录(翻页)
```bash
printf '%s' "<token>" | python "<LIB>/database/query_database_record.py" --token-stdin \
  --database-id "<id>" --page-size 100 [--start-cursor "<next_cursor>"]
# stdout: {"results":[{"_id":"...","问题":{"text":"..."},...}],"next_cursor":"...","has_more":bool}
```
翻页写入参数是 `--start-cursor`,stdout 返回 `next_cursor`/`has_more`。字段值形态:text/select/date 为字符串,multi_select 为字符串数组。

### 写入记录
```bash
printf '%s\n%s' "<token>" '{"database_id":"<id>","records":[{...PropertyValue map...}]}' \
  | python "<LIB>/database/batch_add_database_records.py" --token-stdin --stdin
```
records 每项为 `{字段名: {"类型": 值}}`,1~100 条。

### 更新记录
```bash
printf '%s\n%s' "<token>" '{"database_id":"<id>","records":[{"record_id":"<id>","properties":{...}}]}' \
  | python "<LIB>/database/batch_update_database_records.py" --token-stdin --stdin
```
只传要改的字段。具体入参以脚本文件头 docstring 为准。

### 删除记录
```bash
printf '%s\n%s' "<token>" '{"database_id":"<id>","record_ids":["<id>"]}' \
  | python "<LIB>/database/batch_delete_database_records.py" --token-stdin --stdin
```
`--record-ids` 要传 JSON 数组字符串,用 `--stdin` 更稳妥。

### 上传 HTML 报告
```bash
printf '%s' "<token>" | python "<LIB>/page/import_html.py" --token-stdin \
  "<html路径>" --parent-id "<root_node_id>" --space-id "<space_id>" \
  --file-name "技术周报_YYYY-Www.html"
# stdout: KS_IMPORT_OK <JSON>,从中取 url
```
**硬门**:HTML 中不得有第三方图片/脚本外链(本技能模板全内联,零 `<img>`,天然通过)。同周重跑加 `--node-block-id <旧id>` 覆盖。

## 输出约定

- 脚本失败一律 stdout 输出 `{"error":"..."}`,exit 0,必须检查输出里有没有 `error` 键,不能只看 exit code。
- 出错读 `LIB/error_handling.md` 错误码行动表,只执行一条动作;参数类错误修正后最多重试 1 次。
- 任何脚本输出都不得回显给用户 token、database_id、node_id 之外的内部信息;对外只给资料库链接。
