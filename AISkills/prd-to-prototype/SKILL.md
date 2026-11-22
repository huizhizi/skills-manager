---
description: 根据已确认 PRD 生成可交互原型。当用户提供 prd-writer 生成的 PRD、普通 PRD 或完整产品规格，并要求“根据 PRD 做原型”“生成 UI 原型”“把需求文档变成可点击页面”“制作移动端/PC 端 Demo”时使用。流程：解析 PRD → 只补问关键缺口 → 确认端与范围 → 确认视觉方向 → 生成离线单文件 HTML 原型。不从产品想法直接生成 PRD。
name: prd-to-prototype
---

# PRD to Prototype

将已确认产品需求转译成可点击、可演示、可追踪的离线单文件 HTML 原型。

## 工作边界

- 输入：`prd-writer` 生成的 PRD、普通结构的 PRD 或完整产品规格。
- 只有产品想法或需求未确认时，停止并建议先使用 `prd-writer`。
- 不生成或改写 PRD，不擅自增加产品范围，不把原型制作决策回写 PRD。
- 原型制作决策由本技能单独确认，不要求 PRD 预先包含“原型交接规格”。

## 必读资源

- 解析、章节映射与缺口判断：先读 [references/prd-mapping.md](references/prd-mapping.md)。
- 原型构建与质量检查：完整读 [references/prototype-quality.md](references/prototype-quality.md)。
- 制作说明模板：读取 [assets/prototype-brief-template.md](assets/prototype-brief-template.md)。

## 工作流

### 1. 读取并解析 PRD

按 `references/prd-mapping.md` 提取产品概述、目标用户、角色权限、核心流程、业务规则、页面、特殊状态、验收和范围。优先保留 PRD 已有章节结构；缺少稳定 ID 时按映射文件规则分配本地 ID。

### 2. 判断关键缺口并补问

只补问会影响产品行为判断的缺口。一次最多 5 问，每问先给出推荐方案。未回答的缺口写入 `prototype-brief.md` 的“原型假设”，不阻塞后续流程。

### 3. 确认 A：原型端与范围

完整展示下表，并单独请求确认。回复“确认”只确认当前步骤，不代表确认视觉方向。

| 端 ID | 端类型 | 适用角色 | 页面 ID/名称 | 必须呈现内容 | 必须可操作交互与关键状态 | 目标视口 | 输入方式 | 适配方式 | 本次不做 |
|---|---|---|---|---|---|---|---|---|---|
| T-001 | Web / 移动 Web / 原生 App / 小程序 / 飞书或企微内应用 / 其他 |  |  |  |  |  | 触控 / 鼠标键盘 | 固定 / 响应式 / 独立设计 |  |

明确说明：“此次确认只适用于原型端与范围，不代表已确认视觉方向。”获得明确回复后记录“原型端与范围确认：已确认”。

### 4. 确认 B：视觉方向

只有确认 A 完成后才能进入。提供 2-3 套有实质差异的候选；每套包含方案 ID、设计关键词、主辅色与语义色、信息密度、导航与布局、组件气质、字体层级、参考方向和禁用项。

- 生图工具可用时，为每套候选分别生成一张参考图，保存到 `outputs/<项目名>/prototype/visual-options/V-xxx.png`。
- 生图工具不可用或某套失败时，不重试；为该套生成 Mermaid 首页线框，写明降级原因。
- 将参考图或 Mermaid 与方案说明一起展示，再请求选择。获得明确选择后记录“视觉方向确认：已确认”。

### 5. 生成原型制作说明

两项确认完成后，按 `assets/prototype-brief-template.md` 写入 `outputs/<项目名>/prototype/prototype-brief.md`，包含来源 PRD、版本与位置、页面 ID 映射、端与范围、视觉候选与最终选择、确认记录、MVP 原型范围、原型假设和差异。

### 6. 构建离线单文件原型

按 `references/prototype-quality.md` 构建一个 `index.html`。所有样式、脚本、图标和必要图形内联；不依赖网络、CDN、外部字体或远程图片。用 `data-view="P-xxx"` 表示视图，用 `data-route="P-xxx"` 表示导航目标，用 `data-state="loading|empty|error|success|disabled"` 标记需要验证的状态。

### 7. 检查与交付

检查所有确认视口、核心路径、返回路径、表单、弹窗、状态和窄屏表现；修复溢出、遮挡、断链和不可操作控件。交付：

```text
outputs/<项目名>/prototype/
├── visual-options/
│   └── V-xxx.png（仅图片生成成功的候选）
├── prototype-brief.md
└── index.html
```

返回原型与制作说明链接，报告覆盖的页面 ID、核心交互、状态、确认记录和采用的假设。

## 变更规则

- 产品功能、规则、权限或主流程变化：停止受影响部分，要求回到 PRD 修订。
- 端、页面覆盖或交互演示范围变化：只回到确认 A，并同步更新确认单和受影响原型。
- 视觉方向、导航或布局模型变化：只回到确认 B，并同步更新确认单和原型。
- 用户最新指示与 PRD 不一致：不擅自改 PRD；列出差异，涉及产品事实时等待 PRD 修订，只涉及原型决策时记入确认单。
