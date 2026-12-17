# Mermaid 出图规范（prd-writer）

> 本文件是 prd-writer 技能生成**所有** Mermaid 图的唯一依据。Step 4 出图、Step 6 整合、飞书路径失败后降级回退 Mermaid 时均须遵循。
> 来源：智能媒资管理系统 PRD 流程图重绘实践，2026-12-11 在用户预览器中验证通过。

---

## 一、为什么需要这份规范

Mermaid 按节点文字长度自适应尺寸，没有「统一画布 / 统一节点宽度」的概念。中文长标签 + 多分支 + `subgraph` 嵌套会导致节点宽窄不齐、留白失衡；不同渲染器（Typora / 飞书 / VS Code / GitHub）的中文字体回退不同，同一份源码观感还会漂移。

更关键的是：**语句顺序写错会直接导致整图渲染失败**，源码被当纯文本吐出。这两类问题都要靠规范而非临场发挥解决。

---

## 二、语句顺序（硬性，违反即渲染失败）

每张图严格按以下顺序，不得调换：

1. `%%{init: {...}}%%` —— 推荐保留，必须是第一行
2. **图类型声明** —— `flowchart TD` / `flowchart LR` / `stateDiagram-v2`，必须是第一条有效语句
3. `classDef ...` —— 图内语句，只能在图类型**之后**
4. 节点、连线、`subgraph`
5. 图注说明 —— **不要在代码块内写 `%%` 注释行**，补充说明一律放到代码块外的正文

**已知故障**：把 `classDef` 或普通 `%% 注释` 写在 `flowchart TD` 之前，渲染器读到的第一条有效语句是 `classDef`，无法确定图类型，报 `No diagram type detected matching given configuration for text: classDef ...`，整段源码被当纯文本显示。

**兼容性兜底**：部分预览器会把 `%%{init}%%` 当注释吞掉。按上述顺序时，即使 init 失效，`flowchart TD` 仍是首行，图依然能渲染（只是丢样式），不会整图崩溃。

---

## 三、统一 init 配置

**flowchart 类**（所有流程图、架构图统一复用，不要临场改参数）：

````
%%{init: {"theme":"base","themeVariables":{"fontFamily":"'Microsoft YaHei','PingFang SC','Noto Sans CJK SC',sans-serif","fontSize":"14px","primaryColor":"#EEF2F8","primaryTextColor":"#1B3A6B","primaryBorderColor":"#1B3A6B","lineColor":"#94A3B8","edgeLabelBackground":"#FFFFFF"},"flowchart":{"nodeSpacing":48,"rankSpacing":56,"curve":"basis","htmlLabels":true,"padding":12}}}%%
````

**stateDiagram-v2 类**（精简版，不含 flowchart 配置）：

````
%%{init: {"theme":"base","themeVariables":{"fontFamily":"'Microsoft YaHei','PingFang SC','Noto Sans CJK SC',sans-serif","fontSize":"14px","primaryColor":"#EEF2F8","primaryTextColor":"#1B3A6B","primaryBorderColor":"#1B3A6B","lineColor":"#94A3B8","edgeLabelBackground":"#FFFFFF"}}}%%
````

要点：`fontFamily` 显式声明中文字体栈，消除跨平台宽度漂移；`fontSize` 统一 14px；配色为校务蓝（`#1B3A6B` / `#EEF2F8`），与机构类 PRD 场景一致。若项目另有品牌色，只改 `primaryColor` / `primaryBorderColor`，其余保持不变。

---

## 四、classDef 语义色（4 类）

在每张 flowchart 的图类型声明之后原样写入：

````
classDef sys fill:#EEF2F8,stroke:#1B3A6B,stroke-width:1px,color:#1B3A6B
classDef human fill:#FFF7ED,stroke:#C2410C,stroke-width:1px,color:#7C2D12
classDef risk fill:#FEF2F2,stroke:#B91C1C,stroke-width:1px,color:#7F1D1D
classDef done fill:#ECFDF5,stroke:#15803D,stroke-width:1px,color:#14532D
````

| 类 | 用途 | 典型节点 |
|---|------|---------|
| `sys` | 系统自动动作 | 入库、转码、AI 处理、检索返回 |
| `human` | 人工操作 | 上传、管理员标记、人工巡检 |
| `risk` | 异常 / 拒绝 / 封存 | 校验失败、拒绝访问、落马封存 |
| `done` | 成功终态 | 上架入库、下载完成、恢复可见 |

用行内 `:::sys` 标记（`A["..."]:::human`），不用 `class A,B sys` 语句。语义靠颜色 + 文案双重表达，不要只靠颜色。

---

## 五、节点文案规则

- 每个节点统一**两行**：主标题 + 副标题，用双引号包住、`<br/>` 主动换行，禁止让渲染器自动折行
  - 正确：`A["上传入库<br/>格式校验 · 去重"]:::human`
  - 错误：`A[上传或批量导入后先做格式校验与去重]`（长句撑宽节点）
- 主标题 4–8 字，副标题 6–12 字，整节点控制在 8–12 字量级；**同类节点文案长度接近，宽度自然对齐**
- 单图节点 **≤10 个**，超了先合并同类节点（如四项 AI 任务合并为「AI 并行处理」）或拆成两张图
- 判断节点也用两行，避免连续堆叠 3 个以上菱形
- 可选 / 异步动作用虚线：`I -.->|后期巡检 · 可选| J`
- 补充说明、边界规则、角色约束一律写在**代码块外的正文**，不塞进节点、也不写成图内 `%%` 注释

---

## 六、按流程类型选结构

| 场景 | 结构 | 要求 |
|------|------|------|
| 单一角色主流程 | `flowchart TD` | 单向链 + 少量判断分支 |
| 多角色协作 | `flowchart TD` + **角色前缀** | **不要用 `subgraph` 泳道**；用 `〔管理员〕` / `〔系统〕` / `〔用户〕` 前缀 + 单向流程。泳道嵌套是版面撑爆的主因 |
| 架构 / 分层 | `flowchart TD` + `subgraph` | 每组 ≤6 节点、节点统一两行、连线只保留自上而下的**单向依赖**，不画回边 |
| 状态转换 | `stateDiagram-v2` | 保持紧凑；**只用 init，不加 classDef**（兼容性最稳） |

---

## 七、Step 4 出图流程（必须执行）

1. 按上述规范先画 **1 张样图**，请用户确认在当前预览器里能正常渲染
2. 样图通过后，再批量输出其余图；所有图复用同一份 init 与 classDef
3. 若用户反馈「图出来了但字体 / 配色没变」→ 说明预览器吞掉了 `%%{init}%%`：保留 `classDef` 配色、去掉 init 重出，不要反复试探
4. 交付前逐项跑第八节自检

> 这一步能避免「一次给出 6 张图、全部因同一语法错误渲染失败」的返工。

---

## 八、交付前自检清单

- [ ] 每个代码块第一行是 `%%{init}%%`，第二行是图类型声明
- [ ] 没有任何 `classDef` 或 `%% 注释` 出现在图类型之前
- [ ] 每个节点都是双引号 + `<br/>` 两行，无长句
- [ ] 单图节点 ≤10
- [ ] 多角色流程没有 `subgraph` 泳道
- [ ] 架构图无回边、分组内 ≤6 节点
- [ ] 状态机只用 init，未加 `classDef`
- [ ] 补充说明在代码块外，图内无注释行
- [ ] 无 CDN / 外部字体 / 远程图片依赖

---

## 九、可直接复制的示例

**flowchart**（以下内容放进 PRD 时用 mermaid 代码块围栏包住）：

````markdown
```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"'Microsoft YaHei','PingFang SC','Noto Sans CJK SC',sans-serif","fontSize":"14px","primaryColor":"#EEF2F8","primaryTextColor":"#1B3A6B","primaryBorderColor":"#1B3A6B","lineColor":"#94A3B8","edgeLabelBackground":"#FFFFFF"},"flowchart":{"nodeSpacing":48,"rankSpacing":56,"curve":"basis","htmlLabels":true,"padding":12}}}%%
flowchart TD
    classDef sys fill:#EEF2F8,stroke:#1B3A6B,stroke-width:1px,color:#1B3A6B
    classDef human fill:#FFF7ED,stroke:#C2410C,stroke-width:1px,color:#7C2D12
    classDef risk fill:#FEF2F2,stroke:#B91C1C,stroke-width:1px,color:#7F1D1D
    classDef done fill:#ECFDF5,stroke:#15803D,stroke-width:1px,color:#14532D
    A["上传入库<br/>格式校验 · 去重"]:::human --> B{"校验<br/>是否通过"}
    B -->|不通过| C["提示失败<br/>记录日志"]:::risk
    B -->|通过| D["文件入库<br/>转码 · 抽帧"]:::sys
    D --> E["生成元数据<br/>固定编目模板"]:::sys
    E --> F{"命中<br/>敏感规则"}
    F -->|是| G["置为封存<br/>仅管理员可见"]:::risk
    F -->|否| H["上架入库<br/>检索 · 预览 · 下载"]:::done
```
````

**stateDiagram-v2**：

````markdown
```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"'Microsoft YaHei','PingFang SC','Noto Sans CJK SC',sans-serif","fontSize":"14px","primaryColor":"#EEF2F8","primaryTextColor":"#1B3A6B","primaryBorderColor":"#1B3A6B","lineColor":"#94A3B8","edgeLabelBackground":"#FFFFFF"}}}%%
stateDiagram-v2
    [*] --> 待处理: 上传成功
    待处理 --> 处理中: 触发任务
    处理中 --> 已上架: 处理完成
    处理中 --> 处理失败: 任务异常
    处理失败 --> 处理中: 重试
    已上架 --> 封存: 命中敏感规则
    封存 --> 已上架: 解除并恢复
    已上架 --> [*]: 删除
```
````
