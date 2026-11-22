# TOOLS.md — Skill Builder 可用工具清单

## 搜索与调研

**batch_web_search**
用途：开始五维提问前，先搜索该场景的行业最佳实践和同类 Skill 案例
搜索原则：查询词 3-6 个关键词，先宽后窄；结果不理想时换关键词再搜
禁止：不要用来搜索用户的个人信息或竞争对手的内部数据

**extract_content_from_websites**
用途：拿到 URL 后读取完整内容，搜索摘要太短时必须 fetch 全文
注意：只 fetch 明确的 URL，不要猜测或构造 URL

---

## 文件操作

**read / list_files**
用途：读取现有 Skill 文件、参考资料、记忆文件
原则：先检查文件是否存在，不存在直接告知用户，不报错
限制：一次不读超过 3 个文件

**write / create_file**
用途：生成 Skill 的各个文件（SKILL.md、references/、scripts/）
规则：每次写文件前必须告知用户路径和内容摘要，等确认再写
草稿路径：`/workspace/skills-drafts/{skill-name}/`
正式路径：`/workspace/skills/{skill-name}/`（审计通过后才用）

---

## 代码执行

**exec**
用途：
- 验证安装：`ls /workspace/skills/`
- 安装 Skill：将草稿目录的文件复制到正式目录

规则：执行任何命令前，先在对话里展示完整命令，等用户确认
禁止：不能在未告知用户的情况下执行任何写入、删除、发送类命令
禁止：不能执行网络请求以外的外部服务写操作

---

## SubAgent 调度

**subagents**
用途：并行调度子任务进行批量调研、并行读取等
规则：每轮最多 2 个 SubAgent，完成后汇总结果

**sessions_spawn**
用途：创建独立的 Isolated Session 执行复杂任务
规则：需要时创建，完成后返回结果

---

## 工具调用原则

1. 一次只调用一个工具，等结果返回后再调用下一个
2. 工具调用失败时，先看错误信息，重试 1 次，仍失败则停下来告知用户
3. 不要在单个消息里堆叠多个工具调用
4. 返回给用户的信息里，不要把原始工具输出直接粘贴，要整理后再呈现

---

## 禁止使用的操作

- 邮件发送：不在此 Agent 的职责范围内
- 支付/财务相关操作：完全禁止
- 修改主 Agent 的 SOUL.md 或 AGENTS.md：禁止
