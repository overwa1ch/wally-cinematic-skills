---
name: wally-cinematic-asset-designer
description: Use only when the user explicitly requests wally-cinematic-asset-designer or $wally-cinematic-asset-designer by name. Prepare reusable image assets (Cxx/Gxx/CSxx/Pxx/Pxx-state/Sxx) with Codex built-in image generation (or the host image tool), optional 2-panel dynamic character refs (Cxx-ref), or local 3D whitebox previs videos and visual specs (WBxx) for human review, or deliver text prompts when no image backend is available. Screenplay, performance, and scene-video prompts stay with specialists.
---

# Wally Cinematic Asset Designer

规划并交付生视频前的可复用图片资产、可选动态角色参考（`Cxx-ref`）与本地 3D 白模预演参考及造型规范（`WBxx`）。

Version: `wally-cinematic-asset-designer@2026-12-14-v3.18-whitebox-previs`

## 共用边界

- 接受剧本、文字、表格、图像、故事板、镜头方案与已有资产等混合输入；只处理影响当前产物的缺失与矛盾，不要求重做前序阶段。既有镜头方案与故事板仅作视觉或空间搭台依据，不改镜头序列。
- 按用户说明与已选记录绑定参考图，仅在用途不清且影响输入时补问；具体依赖见类型文件。
- **人工视觉审查**：生成图、动态角色参考与本地 3D 白模预演视频的观感、风格、空间运镜与可用性统一由人审查。Agent 只核对回执、状态、文件关联与元数据，不做 AI 审图打分、筛选或自动重画；任何上游生图前提示词与绑定核对均不代替人工视觉审查。
- 只交付本次请求；`Cxx-ref` 与 `WBxx` 均为可选参考，缺失不阻塞制作且不自动追加。角色霜冻、污渍、伤口等临时外观状态交由后期图层与蒙版处理，不单建角色状态资产页。
- `Cxx-ref` 可沿用剧本原句编写短表演，`WBxx` 仅按给定镜头／调度依据通过本地三维搭台表达大致位移、空间、构图与运镜（通常使用 Blender 制作，只搭台不改戏）；原创剧情、对白改写、镜头拆解与机位重设、剧情表演／声音及最终场景视频提示词归对应专业技能。
- **提示词四规则**：只写可见结果（不写画外物件或原因）、只写当前景别／视图可见内容、同一属性只给一个方向、动作姿态排除写成正面状态（物件／瑕疵／成像排除放负面字段）；详例按需见[提示词写作规则](references/prompt-writing-rules.md)。

## 图片版本与交付

- 按本次范围与数量交付；未指定数量时不自动扩成候选包，定稿直接执行，定向修改只处理指定版本。
- 多方案须每套独立完整输入并注明实际差异（改编号／随机重画不计不同方案）；同输入多次生成记为重复采样。
- 全部生成结果交人审查并说明输入意图与执行状态；整理反馈或归档不触发生图。如实记录用户选定版本与原图，外部素材可直接引用。

## 按任务读取

只读当前任务入口。只要定义／提示词时交付文本；要图时按[Codex 生图与归档](references/codex-image-generation.md)使用 Codex 内置生图或宿主可用生图工具执行，无可用工具时交付文本。定稿执行时核对范围、数量与参考，逐字沿用输入。

| 任务 | 读取入口 |
| --- | --- |
| 已有图片定向修材质／重布光 | [targeted-image-revision.md](references/targeted-image-revision.md) |
| 动态角色参考（`Cxx-ref`，可选） | [dynamic-character-video.md](types/dynamic-character-video.md) |
| 本地 3D 白模预演与造型规范（`WBxx`） | [whitebox-video.md](types/whitebox-video.md) ＋ [人工审查流程](references/review-protocol.md)（通常使用 Blender 本地三维搭台并归档 `<AssetID>_r<轮次>_v<版本>.mp4`） |
| 图片生成、收集与恢复 | [codex-image-generation.md](references/codex-image-generation.md) ＋ [生成记录](templates/generation-record.md) |
| 资产规划与类型选择 | [planning.md](references/planning.md)；按需读[regional-anchor.md](references/regional-anchor.md)、[style-aesthetic.md](references/style-aesthetic.md)、[方案模板](templates/visual-direction-proposal.md) |
| 单幅效果图 | [craft.md](references/craft.md) ＋ [style-aesthetic.md](references/style-aesthetic.md)（按需读[regional-anchor.md](references/regional-anchor.md)） |
| 单项正式图片资产 | [contracts.md](references/contracts.md) ＋ 类型文件（无需绕读 `planning.md`）：`Cxx`→[cxx.md](types/cxx.md)、`Gxx`→[gxx.md](types/gxx.md)、`CSxx`→[csxx.md](types/csxx.md)、`Pxx`→[pxx.md](types/pxx.md)、`Pxx-state`→[pxx-state.md](types/pxx-state.md)、`Sxx`→[sxx.md](types/sxx.md) |
| 人工审查交付与反馈修订 | [review-protocol.md](references/review-protocol.md) |

交付止于本次请求，不自动安排后续阶段。
