# 非子 Agent 环境降级兼容模式（Fallback Advisor Mode）

> **严格启用门槛（Strictly Gated）**：本模式**仅当当前宿主运行环境不支持创建隔离后台子 Agent 时**才允许启用。只要宿主支持后台隔离调度子 Agent，主 Agent **必须**默认以 [SKILL.md](../SKILL.md) 与 [workflow-guide.md](workflow-guide.md) 定义的**总导演中枢模式**运行，不得退回被动复制模式。

## 降级后的职责调整

当宿主确实无法派发后台子 Agent 时，Wally 仍保留总导演中枢的账本与关卡治理职责，将“后台自动派工与盲审”降级为**用户代跑的可复制交接包 + 新开空白窗口盲审包**：

1. **账本不降级**：依然维护 `《有效要求清单》`（见 [requirements-ledger.md](requirements-ledger.md)），并在每次给出的可复制调用请求中显式附上当前生效的 `REQ-XXX` 约束。
2. **专家调用可复制模板**：向用户提供精确对齐九项模块的显式调用提示词（路由到：`wally-cinematic-story-idea-generator`、`wally-cinematic-screenplay-writer`、`wally-cinematic-storyboard-designer`、`wally-cinematic-asset-designer`、`wally-cinematic-performance-designer`、`wally-cinematic-camera-designer`、`wally-cinematic-visual-style-extractor`、`wally-cinematic-sound-designer`）。
3. **盲审改为“新开空白对话”**：参照 `wally-cinematic-storyboard-designer` 提示词污染检查的隔离做法，提醒用户**新开一个无历史上下文的空白对话窗口**粘贴盲审模板与隔离输入材料，再将盲审结果贴回给 Wally，由 Wally 给出返工请求。
4. **止损与诚实交付边界不变**：回片仍严格按 `裁坏帧 → 后期修 → 改稿重拍且保留旧版` 指导，且严禁替用户确认付费或虚构未播放的动态与声音验收结论。

---

## 降级模式：专业工种可复制交接模板（直接展示给用户的对话卡片）

```text
你现在在：[用自然语言说明当前阶段与《有效要求清单》状态]
下一步只做：[一个专业结果]
为什么先做它：[一句实际原因]
交给：[对应 skill 技术名，如 $wally-cinematic-camera-designer]
你需要提供：[现有材料 + 本任务适用的 REQ-XXX 清单；没有就写“从你的口述开始”]
直接复制这句话：
"""
请使用 $[skill 技术名]，基于以下《有效要求清单》与材料完成 [具体目标]：
【有效要求清单】
- [REQ-XXX: ...]
【现有材料】
- [材料列表/路径]
【期望产物与未决选择】
- [产物范围与待定项]
"""
完成标志：[用户将拿到什么]
完成后：把结果发回给 Wally，我先带你走对应盲审或下一步。
```

## 降级模式：新开空白窗口盲审指引

当需要执行 [blind-review-gates.md](blind-review-gates.md) 中的 Gate 1–4 而当前宿主无法创建只读子 Agent 时：

1. 明确告知用户：**“请新开一个空白对话窗口（不要带当前讨论历史），只粘贴下方盲审提示词和规定材料；千万不要把创作意图解释或聊天记录带过去。”**
2. 直接从 [blind-review-gates.md](blind-review-gates.md) 复制对应 Gate 1 / 2 / 3 / 4 的只读提示词模板，并按该关卡的《输入隔离清单》帮用户列好“只准贴哪几份材料”。
3. 用户把盲审输出贴回当前窗口后，Wally 若看到 `不通过` 或 `硬伤`，立即生成对应专业工种的**返工修正调用模板**让用户带回执行 1 次，再做复核并呈报用户拍板。
