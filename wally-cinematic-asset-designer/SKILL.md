---
name: wally-cinematic-asset-designer
description: Use only when the user explicitly requests wally-cinematic-asset-designer or $wally-cinematic-asset-designer by name. Prepare image assets, voice references, dynamic character/prop references, or local 3D whitebox previs to the requested specifications.
---

# 影视资产工具箱

Version: `wally-cinematic-asset-designer@2026-12-25-v3.19-asset-toolbox`

创作不按固定顺序，按项目实际进度和需求直接选用或组合下列资产与做法。时间充裕时按高质量拆分路径做稳，时间紧张或已有可用素材时直接简出或复用；定向修改只动指定部分。

## 资产与能力

只列[资产清单](references/planning.md)时，仅读本页和清单页。制作具体资产时再按需读取对应规格；设定类图片资产（Cxx/Gxx/Sxx/Pxx）共用[图片提示词规范](references/contracts.md)。

### 角色与生物

- [单人 Cxx](types/cxx.md)　时间充裕时先分做面部与服装再单轮合成三栏图（正面无头全身｜背面完整全身｜微 3/4 肖像特写）；时间紧张可直接一步出图。
- [匿名群演 Gxx](types/gxx.md)　同类群演 6–8 人，单排站在同一地线上，每人全身入画。
- [角色声音 VOxx](types/voxx.md)　12–20 秒纯净干声参考样本，跨镜头锁定角色或旁白音色。
- [动态角色参考 Cxx-ref](types/dynamic-character-video.md)　默认 10–15 秒双格视频，结合人物设定量身定制姿态习惯、微表情、声音与口型。

### 场景与空间

- [地点 Sxx](types/sxx.md)　无人物空场景参考图；时间充裕时先分做空间灰模与材质样本再锁布局合成，时间紧张可直接出图。

### 道具

- [基础道具 Pxx](types/pxx.md)　单一主视图完整呈现道具；复杂或机械结构可直接出图，需严格锁定三维几何尺度或已有 3D 模型时按需先做本地 3D 白模再材质化。
- [动态道具参考 Pxx-ref](types/pxx-ref.md)　复杂或机械连动道具的多角度与运作动态参考（按需）。

### 场次预演与单帧

- [白模预演 WBxx](types/whitebox-video.md)　本地 3D 无声视频，呈现构图、运镜、角色调度和剪辑节奏。通常用 Blender 制作（沿用包内脚本校验）。
- [单幅效果图](references/craft.md)　独立剧情静帧或气氛效果图（按需）。

## 交付

- 只要提示词时交付文本；需要出图或归档时按[生图与归档](references/image-generation-execution.md)执行，定稿提示词逐字沿用。
- 交付全部结果由用户选定；[已有图片修订](references/targeted-image-revision.md)按需使用。仅在用户明确要求检查时读取[资产检查](references/review-protocol.md)。
