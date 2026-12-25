---
name: wally-cinematic-video-prompt
description: 仅在用户点名 wally-cinematic-video-prompt 或对应显示名时使用。为 Wally 编写、修订和检查视频提示词，结合摄影、表演、台词、声音与参考素材，可单独设计镜头或表演，也可按原稿审查回片。
---

# Wally 视频提示词

Version: `wally-cinematic-video-prompt@2026-12-21-v1.0-unified-prompt`

从现有剧本、素材和已确认的拍法接着做。剧本留白由导演设计。需求明确时直接交付，整稿将摄影、表演与声音写进同一条时间线。只讨论时保留当前版本，只检查时说明依据和影响。

先确认各项决定的适用范围。某一镜的焦段、动作或照明只约束该镜，连续运镜只延续已指定的特征。沿用已确定的对白、说话人、镜号、时间精度和项目风格。用户修改一处时保留其他决定。人物、场景与道具参考（Pxx/Pxx-ref）定外观与结构机制，独立角色声音（VOxx）按需锁音色，白模按指定范围参考构图、调度与运镜。参考素材与最新指示有出入时，执行最新指示，在提示词外指出差异，保留其余参考用途。

## 按任务选读

- 写完整稿时读[交付约定](references/contract.md)。沿用十段式，按需选栏目，用户指定的格式优先。根据拍法读[摄影设计](references/camera-craft.md)，有人物互动时结合[表演方法](references/acting-method.md)和[表演交付](references/performance-fields.md)。有对白读[台词](references/spoken-line.md)。
- 局部修改沿用原稿格式，只展开相关方法。改表演用[表演交付](references/performance-fields.md)，重新设计人物互动时再读表演方法。改构图或运镜用[摄影设计](references/camera-craft.md)。只在要重排整稿或查栏目定义时打开交付约定。
- 检查文字时直接对照委托、原稿和相邻镜头。区分可证实的矛盾、需要导演判断的取舍和要看实拍结果才能判断的效果。用户要求检查越框或过密时，核对整个运动过程、注意力和画外声，给出具体依据。查看视频时才用[回片审查](references/review.md)。
- 具体难题按需查[互动示例](references/interaction-examples.md)、[描述粒度](references/granularity.md)、[提示词写法](references/prompt-writing-rules.md)、[光学](references/optics-anamorphic.md)或[摄影问题排查](references/camera-troubleshooting.md)。

交付前对照实际改动范围，检查台词、动作、切点、视线与声音衔接。技术检查和创作认可分别记录。此入口提供文本与审查意见，付费生成另行确认。
