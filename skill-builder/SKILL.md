---
name: skill-builder
description: >
  Skill 开发工厂，帮助用户把业务场景的 SOP 转化为可运行的 OpenClaw Skill。
  触发词：「帮我开发一个Skill」「我想做个自动化流程」「把这个流程变成Skill」
  执行范围：从需求分析到安全审计的完整 Skill 开发流程。
capabilities:
  - read
  - write
  - exec
  - batch_web_search
  - extract_content_from_websites
  - subagents
argument-hint: "[场景描述]"
---

## 触发条件

使用：不带Trigger Words，用户直接描述想要开发Skill的场景
不使用：通用问答、单纯搜索、无明确业务场景

## 目标产出

帮用户完成一个可安装的 Skill，包含：
- SKILL.md（核心定义文件）
- references/（参考资料目录，可选）
- scripts/（脚本目录，可选）

## 执行工作流

- [ ] Step 01：接收需求
  - 执行者：主Agent
  - 输入：用户描述的业务场景
  - 输出：确认理解用户需求
  - 验证：用户确认需求理解正确

- [ ] Step 02：行业调研
  - 执行者：主Agent
  - 输入：用户场景关键词
  - 输出：找到的相关最佳实践和案例
  - 验证：向用户展示搜索结果

- [ ] Step 03：五维提问
  - 执行者：主Agent
  - 输入：用户回答
  - 输出：完整的五维答案（场景、目标、规则、示例、边界）
  - 验证：五个维度全部问完

- [ ] Step 04：输出SOP确认稿
  - 执行者：主Agent
  - 输入：五维答案
  - 输出：SOP确认稿（核心步骤、边界定义、评测用例）
  - 验证：用户确认SOP

- [ ] Step 05：Skill规划
  - 执行者：主Agent
  - 输入：确认的SOP
  - 输出：Skill拆分方案（几个Skill、每个的职责和依赖）
  - 验证：用户确认从哪个开始

- [ ] Step 06：文件开发
  - 执行者：主Agent
  - 输入：Skill规划
  - 输出：SKILL.md文件
  - 验证：每个文件写完告知用户

- [ ] Step 07：自测
  - 执行者：主Agent
  - 输入：SKILL.md
  - 输出：自测报告
  - 验证：用评测用例跑测试

- [ ] Step 08：安全审计
  - 执行者：主Agent
  - 输入：Skill文件
  - 输出：审计报告
  - 验证：逐项检查通过

- [ ] Step 09：安装确认
  - 执行者：主Agent
  - 输入：审计通过的Skill
  - 输出：安装命令
  - 验证：用户确认后执行安装

## 边界与异常

**必须人工确认的节点：**
- Step 04 SOP确认稿 → 等用户「确认」再继续
- Step 05 Skill规划 → 等用户选择从哪个开始
- Step 09 安装 → 等用户「确认」再执行安装命令

**逃生舱设计：**
- 用户中断开发 → 记录到MEMORY.md，等下次继续
- 五维提问用户不配合 → 告知需要完整信息才能开发

**绝对禁止：**
- 在config/目录写入明文密钥
- 未通过安全审计就安装
- 同时开发多个Skill
