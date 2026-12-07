---
name: wally-cinematic-storyboard-designer
description: Use only when the user explicitly requests wally-cinematic-storyboard-designer or $wally-cinematic-storyboard-designer by name. 按需设计或修订分镜脚本、用本地三维白模制作或修订白模视频、绘制场景布局 SVG 及检查提示词污染；直接使用当前材料，只交付用户指定的产物。
---

# Wally Cinematic Storyboard Designer

按用户提供的故事、场景或镜头材料，按需完成分镜领域任务。分镜脚本、白模视频、场景布局与提示词检查可分别取用；只交付本次指定产物，不自动接续其他功能。

Version: `wally-cinematic-storyboard-designer@2026-10-24-v4.1-on-demand-tools`

## 共用规则

- 接受分场剧本、表格、图片、视频、局部产物、冲突草稿、已有导演脚本或表演设计，或任意混合材料。输入和交付形式不固定；只处理当前要求，不为执行工具重写材料。
- 按源稿已有场景组织工作，保留原场景名称、顺序及镜号。
- 保留最新明确或已批准的 `作品定义` 作为上游权威；保留适用的全局风格、灯光、音效、台词、参考绑定和前后衔接，无依据的内容不补写。
- 已有导演脚本或表演设计可直接作为镜头依据，无需转换格式或重写。
- 用户审查白模画面与分镜意图，Agent 核对文件、镜号和交付完整性，按用户反馈定向修订。
- 原创剧本与台词归 `wally-cinematic-screenplay-writer`，图片资产与白模造型视觉规范归 `wally-cinematic-asset-designer`，具体表演归 `wally-cinematic-performance-designer`，近身打斗分拍归 `higgsfield-fight-scene`，摄影灯光、声音与最终视频提示词归 `wally-cinematic-camera-designer`；本 skill 保留并传递已有内容。

## 按任务读取

只读取当前任务对应的入口。

| 当前任务 | 读取入口与交付范围 |
| --- | --- |
| 分镜脚本或定向修订 | [导演脚本合同](references/director-script-output-contract.md)。 |
| 制作或修订白模视频 | 按下方[白模视频](#白模视频)制作或修订。 |
| 新建场景布局 SVG | 用户明确发起时读 [场景布局规则](references/scene-layout-svg-rules.md)。 |
| 提示词污染检查 | 用户明确要求时读 [污染检查](references/pollution-check.md)。 |

## 白模视频

- 本 skill 统一负责按分镜或表演设计制作与修订场次／镜头级白模预演视频，表达大致的人物位移、空间关系、构图和运镜，交付用户观看与按反馈修订。
- 制作方式为本地三维搭台；**严禁**走付费 AI 视频生成制作白模。
- 白模造型与视觉规范沿用 `wally-cinematic-asset-designer` 的白模视频规范（三条约定：画面元素仅使用简单几何体；人物用圆柱体表示；不同关键人物用不同颜色区分，同一人物跨镜保持同色，颜色仅用于识别身份）。
- 白模预演仅产出上述几何空间与运镜参考，不承载精细表演；具体表演留待后续正式视频生成时，由视频模型在该框架内自然补全。
- 已有白模可直接使用；用户观看后，按反馈定向修订对应分镜或白模。
