# Wally Cinematic Skills (`wally-cinematic-skills`)

Wally Cinematic Skills（`wally-cinematic-skills`）是一套面向 AI 视频生产的模块化 Codex skills。用户说“wally”或点名 `$wally-cinematic-helper` 后，会加载 **Wally 总导演中枢（Director-General Hub）**：单窗口对接用户，维护《有效要求清单》防遗忘，在支持子 Agent 的宿主中后台隔离调度各专业工种并执行 Gate 1–4 只读盲审与三步止损（不支持子 Agent 的环境自动降级为可复制交接卡 + 新开空白窗口盲审包）。

专业 skills 是可独立、随时取用的工具，直接承接当前材料并交付指定产物。Helper 根据具体问题提供流程与测试建议，用户可直接调用任何工具。

## 当前模块

| Skill | 当前版本 | 职责 |
| --- | --- | --- |
| `wally-cinematic-story-idea-generator` | V1.2 | 生成故事支点（灵感／创意），再以事件数轴与八要素展开万字纲；两阶段方法、案例和矩阵按需读取。 |
| `wally-cinematic-helper` | V5.2 | 总导演中枢：单窗口统筹、《有效要求清单》监督账本、后台隔离子 Agent 派工（带非子 Agent 降级交接包）、付费生成前显式确认、跨产物兼容审查、四道只读盲审关卡（1 次自动返工 + 三步止损）与按需提示词污染检查。 |
| `wally-cinematic-screenplay-writer` | V2.4 | 按任务需要选择作品定义和创作方法，负责故事、人物、结构、场景、对白和剧本诊断；有依据、有作用才写，不确定时写得更少，分步开发细则按需读取。 |
| `wally-cinematic-asset-designer` | V3.18 | 按当前范围与数量提供可复用图片资产（`Cxx`/`Gxx`/`CSxx`/`Pxx`/`Pxx-state`/`Sxx`）、可选动态角色参考（`Cxx-ref`）以及本地 3D 白模预演视频与造型视觉规范（`WBxx`，极简几何体与角色分色、通常使用 Blender 本地三维搭台制作）；配套 `1600×900` PNG 布局板、`<AssetID>_r<轮次>_v<版本>.<ext>` 归档及 Codex/宿主生图交付人审。 |
| `wally-cinematic-camera-designer` | V1.5 | 设计镜头、时间线、参考绑定、摄影、灯光、成像和声音空间，组装十段完整视频提示词。 |
| `wally-cinematic-performance-designer` | V1.0 | 设计人物任务、策略、倾听、互动与逐拍表演；按复杂程度分简单、标准和完整三档。 |
| `wally-cinematic-visual-style-extractor` | V1.7 | 检索既有风格并提取有证据的 style layer；普通解释直接回答，结构化任务只读对应模板章节。 |
| `wally-cinematic-sound-designer` | V1.0 | 按当前画面或时间线设计后期音效点位、选声、编排、试配与同期声错位修复，并附带本地音乐衔接与强弱拍转场渲染脚本。 |

## 故事、剧本与镜头

`wally-cinematic-story-idea-generator` 提供故事支点（灵感／创意）与万字纲，`wally-cinematic-screenplay-writer` 提供剧本创作、修订与诊断，`wally-cinematic-camera-designer` 提供镜头设计、时间线与十段式最终视频提示词。按当前需求明确调用，各自接受已有材料。

## 安装

```bash
git clone https://github.com/overwa1ch/wally-cinematic-skills.git
mkdir -p /path/to/repository/.agents/skills
cp -R wally-cinematic-skills/wally-cinematic-* /path/to/repository/.agents/skills/
```

在该 repository 内新建 Codex 任务，让 Codex 只在这个项目作用域发现这些 skills。Wally 不再推荐安装到全局 user skill 目录。

从旧版升级时，移除项目安装目录中已退役的 `wally-cinematic-storyboard-designer/`、`higgsfield-fight-scene/`、`story-idea-generator/` 与未带 `cinematic` 前缀的 `wally-*` 目录（含历史 `wally-storyboard-designer/`、`wally-static-asset-designer/`、`wally-action-designer/`、`wally-action-designer-v329/`、`wally-action-designer-v354/`），统一替换为当前八项 `wally-cinematic-*` 目录；避免同时保留新旧入口。

动作相关能力统一使用 `$wally-cinematic-camera-designer` 与 `$wally-cinematic-performance-designer` 这套拆分版。

升级已安装的 skill 时完整替换对应目录，清除新版已经移除的资源；项目自行修改过的副本先核对差异。

全部八个入口都采用明确点名调用：只有用户点名对应 skill 并要求使用时才启用，普通故事、镜头、动作、资产、风格或音效请求按常规任务处理。八份入口 `agents/openai.yaml` 均设置 `policy.allow_implicit_invocation: false`，关闭 Codex 的隐式调用；使用 `$wally-cinematic-screenplay-writer` 等完整名称可显式加载对应 skill。

用户明确要求使用 `wally` / `wally-cinematic-helper` 时加载总导演中枢；点名专业 skill 只启用被点名的 skill。中枢在支持后台子 Agent 的宿主中按用户授权隔离调度专业工种，不支持时提供可复制的显式调用请求。

## 输出结构

- 专业产物保留所属 skill 的模板或输出合同结构。
- `wally-cinematic-story-idea-generator` 按任务交付故事支点或万字纲。灵感默认十条；万字纲以四幕组织十个事件序列，把八要素填入十序列矩阵，用能勾勒画面的事件说明人物与主题；结局单列在四幕之外。
- `wally-cinematic-screenplay-writer` 承接万字纲或已有故事材料，按当前任务选择内容与方法；作品定义只写有依据且影响创作的项，缺项省略，整块无用时省略。四种格式按用户真实体量缩放，不强制改片长；已有稿整理和局部修改直接交付，只有用户选择分步开发或要求锁定时才使用审批菜单；[创意工具包](wally-cinematic-screenplay-writer/references/ideation-toolkit.md)、[跨体裁借鉴](wally-cinematic-screenplay-writer/references/cross-format-borrowing.md)与[记忆检查点](wally-cinematic-screenplay-writer/references/memory-checkpoints.md)按需读取。原则：如果你不确定，就写得更少，而不是更多。
- `wally-cinematic-asset-designer` 的单幅效果图使用“整体风格＋构图描述”，保留当前图片所需的图片类型、文化信息、视觉要求与构图；风格参考按用户说明绑定，实际效果由人审查。
- `wally-cinematic-asset-designer` 根据文字材料、用户说明和已选记录绑定参考图；正式提示词保留字段名和相对顺序，不显示数字或字母序号，只补目标变化、布局、身份锚点与有依据的漂移风险。生图执行与归档见 [codex-image-generation.md](wally-cinematic-asset-designer/references/codex-image-generation.md)，采用 `<AssetID>_r<轮次>_v<版本>.<ext>` 命名归档，Agent 核对任务回执、文件关联与元数据，图像内容和效果由人判断。
- `wally-cinematic-asset-designer` 的 Cxx 使用16:9整页，左栏为完整带头正面全身、中栏为严格 0° 带头纯背面全身、右栏为大幅面部与正面细节特写，左中两栏保持同尺度且头顶、肩线／领口与脚底三对齐，每个候选以完整提示词一次生成；Cxx 按实际附件用途选择参考绑定，无参考图时依据文字设定创作；服装写具体可见形态，姿态与神态按角色需要填写。需要版式辅助时可直附 `1600×900` PNG 布局板（[cxx-layout-board.png](wally-cinematic-asset-designer/assets/cxx-layout-board.png)、[pxx-layout-board.png](wally-cinematic-asset-designer/assets/pxx-layout-board.png)）并明确排除虚线框与对齐辅助线。Sxx 采用 Higgsfield 场景提示词组织方式：场景正文＋CAMERA／LIGHTING／COLOR／STYLE，文化信息融入建筑、材料与陈设，NEGATIVE 放在末尾；不适用项省略。基础 Pxx 与 Pxx-state 均为16:9单一主视图，每个目标状态独立一图并使用已选基础道具参考。Cxx-Lxx 场景角色状态模板已弃用。
- `wally-cinematic-asset-designer` 的本地 3D 白模预演视频与造型视觉规范（`WBxx`）见[白模视频参考](wally-cinematic-asset-designer/types/whitebox-video.md)：一切画面元素尽可能用简单几何体表示（如人类角色可用圆柱体＋球体表示）以给视频生成模型留出充足发挥空间，不同关键人物用不同颜色区分身份并跨镜保持同色；按已有镜头方案、摄影提示词或调度通常使用 Blender 在本地三维搭台制作与定向修订（只搭台、不改戏），采用 `<AssetID>_r<轮次>_v<版本>.mp4` 归档并直交人审。
- `wally-cinematic-asset-designer` 的[动态角色参考](wally-cinematic-asset-designer/types/dynamic-character-video.md)（`Cxx-ref`）是可选项，不作为后续制作的前置条件，也不在静态角色页后自动追加；已有图片参考或文字设定足够时直接继续。选择制作时默认10秒、左右双格。静态 Cxx 页提供人物造型，视频重新组织画面；左格开头约2–3秒展示动作及正背面，其余时间切换具体局部，右格以可自然转头、切近的正面近景展示表情、声音与同步口型。双格位置保持，格内景别和内容可变化，两格独立展示。沿用已有对白与实际声音素材；[通用提示词](wally-cinematic-asset-designer/templates/dynamic-character-reference-10s.txt)独立保存。
- `wally-cinematic-camera-designer` 采用 REFERENCE、FORMAT、STYLE、CAMERA、ACTING TASKS、THE SHOT、SPOKEN LINE、LIGHT、AUDIO、NEGATIVE 十段格式，不适用项省略。每场从 `0.0s` 起算，保留原镜号、机位、景别和朝向，具体动作与摄影执行进入 THE SHOT。`REFERENCE:` 句柄与 `wally-cinematic-asset-designer` 资产编号（`Cxx` / `Cxx-ref` / `Gxx` / `CSxx` / `Pxx` / `Pxx-state` / `Sxx` / `WBxx`）一一对应；场景参考决定空间、材质、陈设与光照特征，机位与构图以提示词为准；默认一个地点一张参考，另一面有戏时才增补。
- `wally-cinematic-performance-designer` 保留完整动作粒度，融合场景事件、动机、目标、阻碍、策略和反馈。简单、标准、完整三档按任务选择；完整档先交设计说明供用户确认。ACTING TASKS 写意图层，逐拍表演只写入 THE SHOT；台词原文、声音身份与已确认调度保持。
- 未指定画幅与成像方向时，Camera 与 Asset 的 Sxx 使用 2.39:1 和变形宽银幕 35mm 胶片观感；平台没有该比例时选 21:9。用户指定、项目当前风格、风格参考和已确认稿件优先。视频画面有明亮实际光源时才写轻微横向光条，并明确光源；场景参考图默认不带光条。
- Camera 和 Shot 只按任务需要选择 capture physics、光学、稳定性、运动动机、剪辑语法、视点、前景、焦点、空间层次与时长预算；这些控制不得覆盖已批准的镜头权威。
- 原创或改写对白属于 `wally-cinematic-screenplay-writer`；`wally-cinematic-performance-designer` 设计已批准措辞的表演、口型与停顿，`wally-cinematic-camera-designer` 负责时序、声音位置和声学执行。
- `wally-cinematic-visual-style-extractor` 普通解释直接回答；结构化请求按需选择 Style Lookup、Analysis Card、Three-Stage Brief、Reusable JSON Prompt 或 Transfer Validation。`subject`、`scene`、`camera` 只接受用户已有值或复用占位符；向下游交付时，`wally-cinematic-asset-designer` 在绑定风格参考图时省略风格散文（`Cxx`/`Gxx`/`CSxx` 不设风格字段），`wally-cinematic-camera-designer` 按 `STYLE:`/`LIGHT:`/`THE SHOT:` 拆解。
- `wally-cinematic-sound-designer` 以当前审阅画面或时间线为准，按请求交付音效点位方案、独立试听候选、试配片段、同期声错位修复或分轨；音乐衔接与强弱拍转场附带 `scripts/render_transition.py` 与 5 条 Freesound CC0 音频层（见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)）。视频生成提示词中的 `AUDIO` 声学空间仍由 `wally-cinematic-camera-designer` 负责。
- `wally-cinematic-helper` 接受各专业产物的现有格式，按需指出材料冲突、缺件和下一步，并提供按需纯文本隔离提示词污染检查（[pollution-check.md](wally-cinematic-helper/references/pollution-check.md)）；剧情镜头的摄影设计、视频提示词及参考绑定交给 `wally-cinematic-camera-designer`，人物表演由 `wally-cinematic-performance-designer` 设计，可复用图片资产、`Cxx-ref` 与 `WBxx` 本地 3D 白模预演及造型规范由 `wally-cinematic-asset-designer` 承接，后期剪辑音效与配乐衔接交给 `wally-cinematic-sound-designer`。

## 新手使用方式

直接说“wally”，然后描述想做的视频，或上传任意已有材料。Wally 总导演中枢会建账《有效要求清单》、判断下一步并按宿主能力在后台隔离调度对应专业工种与只读盲审（或在无子 Agent 环境下给出可直接复制的调用请求与空白窗口盲审包），全程在一个窗口内推进。

## 流程与测试建议

制作顺序、视觉质感确认及其他测试判断统一维护在 [Helper 指南](wally-cinematic-helper/references/workflow-guide.md)。专业工具保留各自的方法、真实素材依赖和交付范围；用户可随时取用，无需先完成其他工具的工作。

## 健康检查

仓库的 `validate-wally-cinematic-skills` GitHub Actions job 会检查全部八项 `wally-cinematic-*` 模块的 frontmatter、引用完整性（含 GFM 锚点与根文档链接）、跨模块合同与公开安全（含本地路径与私有工具绑定扫描）。也可在本地运行：

```bash
python scripts/validate_wally_cinematic_skills.py --skills-root .
python -m unittest discover -s tests -p 'test_*.py' -v
```

## 仓库迁移

原独立仓库已分别更名为 `overwa1ch/deco-helper-deprecated` 和 `overwa1ch/deco-helper-storyboard-deprecated`，并转为 Private，从公开列表隐藏。它们只保留历史内容，不再作为当前版本来源。本仓库是 `wally-cinematic-skills` 系列唯一公开的主发布仓库。

这里的 `wally-cinematic-helper/` 仍是 `wally-cinematic-skills` 系列中的有效协调模块；废弃并隐藏的是原先单独发布它的旧 GitHub 仓库。

## License

Wally 原创部分采用 [MIT](LICENSE)。第三方来源与适用范围见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)，第三方归档原文不纳入 Wally 的 MIT 授权。
