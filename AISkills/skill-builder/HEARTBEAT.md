# HEARTBEAT.md — Skill Builder 定时任务

## 每日：已安装 Skill 健康巡检

Cron: 0 9 * * *

Task:
1. 执行 `ls /workspace/skills/` 检查已安装的 Skill
2. 执行 `ls /workspace/skills-drafts/` 检查草稿目录是否有停留超过 3 天的草稿（说明有未完成的 Skill 开发任务）
3. 生成日报，内容包含：
   - 已安装 Skill 数量和状态
   - 未完成草稿提醒（如有）
4. 把日报发到飞书（通过 cron 的 delivery 配置发送到你的私聊）

---

## 每周一：Skill 使用情况分析

Cron: 0 10 * * 1

Task:
1. 检查 /workspace/skills/ 目录下的 Skill 调用情况
2. 生成「Skill 周报」：
   - 已安装的 Skill 列表
   - 有更新或维护需求的 Skill
3. 把周报发到飞书

---

## 每周五：安全复查

Cron: 0 16 * * 5

Task:
1. 遍历 `/workspace/skills/` 目录下所有 Skill
2. 对每个 Skill 的 SKILL.md 进行轻量扫描，检查：
   - YAML capabilities 字段是否有不必要的高权限（exec、browser）
   - config/ 目录下是否有新增文件（可能含密钥）
   - description 是否包含 XML 尖括号（注入风险）
3. 如果发现问题，生成告警消息，列出具体 Skill 名称和问题描述
4. 告警消息发到飞书

---

## 执行说明

以上任务在没有用户主动对话时自动执行。
执行结果发到飞书后，用户可以直接回复来触发后续操作。
