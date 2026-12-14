# 总导演中枢工作流指南（Director-General Hub Guide）

供 `wally-cinematic-helper` 按需读取与调度；专业写作、设计与文件处理方法保留在各兄弟 Skill 内。

> 盲审与止损见 [blind-review-gates.md](blind-review-gates.md)；排除项与边界见 [SKILL.md](../SKILL.md#明确排除项与硬性边界)。

## 1. 核心生产原则

1. **生成视频实测为准**：最终画面质感仅由生成视频抽帧核对与用户播放确认，不以提示词或静帧替代。用户已有的生成视频可直接作为证据。
2. **最小必要验证与本地 3D 白模**：本地 3D 白模预演（本地三维搭台，严禁走付费 AI 视频生成；白模造型与颜色规范 `WBxx` 属 `wally-cinematic-asset-designer`，按分镜制作与修订属 `wally-cinematic-storyboard-designer`）用于观察大致位移、空间、构图与运镜，亦可作为视频生成参考；动态角色参考（`Cxx-ref`）为可选素材，缺失不阻塞后续制作。
3. **三态分离**：`已交付`、`已实测`、`用户已批准` 独立记录于 [requirements-ledger.md](requirements-ledger.md)。The user approves creative results.
4. **纯净底片与分轨**：保留无字幕／无水印底片及分离音轨（对白／音效／配乐）供外部非线性剪辑软件（NLE）精修。

## 2. Skill Registry（9 模块职责与派工边界）

全部九项模块均采用显式调用策略（`allow_implicit_invocation: false`）。中枢在支持隔离子 Agent 的宿主中按用户授权派发对应模块；不支持子 Agent 时按 [fallback-advisor-mode.md](fallback-advisor-mode.md) 提供可复制调用请求。

### wally-cinematic-story-idea-generator — 故事支点与万字纲
- **版本与核心契约**：`V1.2`；第一阶段生成故事支点（灵感／创意），第二阶段以四幕十序列与八要素矩阵展开万字纲。
- **何时派工**：需要批量故事支点、方向变体或万字纲时；已有材料直接进入对应阶段，完整剧本交编剧。

### wally-cinematic-screenplay-writer — 编剧
- **版本与核心契约**：`V2.4`；四格式剧本（概念超短片、叙事短片、长片、剧集）创作、修订与诊断；可选 `## 作品定义` 与**锁定对白／旁白原文**（交 `performance` 与 `camera` 执行）。
- **何时派工**：把万字纲或已有故事材料写成剧本、修改或诊断剧本、原创或改写对白／旁白，或处理 Gate 1 剧本返工时。

### wally-cinematic-storyboard-designer — 分镜与白模预演
- **版本与核心契约**：`V4.1`；继承 `## 作品定义`、源场景与镜号，按需交付分镜脚本、本地 3D 白模预演视频（本地三维搭台，不走付费 AI 视频生成）、场景布局 SVG 与按需独立提示词污染检查。
- **何时派工**：需要分镜设计／定向修订、白模预演制作／修订、场景俯视布局 SVG 或分镜提示词污染排查时。

### wally-cinematic-asset-designer — 图片资产与白模规范
- **版本与核心契约**：`V3.17`；规划并交付可复用图片资产（`Cxx` 三栏完整带头版式：左栏正面全身、中栏 0° 纯背面全身、右栏大幅面部特写；`Gxx`/`CSxx`/`Pxx`/`Pxx-state`/`Sxx`/概念图；配套 `1600×900` PNG 布局板与 `<AssetID>_r<轮次>_v<版本>.<ext>` 归档，成图直交人审）、可选动态角色参考（`Cxx-ref`）与白模视觉规范（`WBxx`）。
- **何时派工**：需要角色、群体、比例、道具／状态、地点图片资产、`Cxx-ref` 或 `WBxx` 规范及其修订时。

### wally-cinematic-performance-designer — 人物表演
- **版本与核心契约**：`V1.0`；设计人物意图、策略、倾听互动、逐拍表演与对白说话方式（简单／标准／完整三档，完整档先交设计说明供用户确认）；保留已锁定台词原文，产出 `ACTING TASKS` 与逐拍动作交 `wally-cinematic-camera-designer` 组装。
- **何时派工**：场景涉及人物复杂动机、言行反差、对白交锋、多人互动或回片表演修订时。

### wally-cinematic-camera-designer — 摄影成像与最终提示词组装
- **版本与核心契约**：`V1.5`；设计镜头、时长、时间戳、景别、运镜、视线、2.39:1 变形宽银幕光学、灯光与声学空间，绑定参考素材，组装 **10 段式最终视频提示词**（`REFERENCE:`–`NEGATIVE:`，`THE SHOT:` 支持 timestamp 或连续段落），并负责回片手艺审查与摄影问题排查。
- **何时派工**：需要摄影设计、参考绑定、最终视频提示词组装（简单镜头可不经 `performance` 直写）或回片手艺审查时。

### wally-cinematic-visual-style-extractor — 风格提取
- **版本与核心契约**：`V1.7`；查证既有艺术／影视／摄影术语，三阶段提取可复用风格系统、`Keep/Avoid` 规则、`Reusable JSON Prompt` 与跨主体迁移验证。
- **何时派工**：需要从复杂参考中识别或提取可复用视觉风格规则时。

### wally-cinematic-sound-designer — 后期音效设计
- **版本与核心契约**：`V1.0`；按审阅画面或时间线完成后期剪辑与动效的音效点位、选声试配、同期声错位修复，以及两段配乐衔接与强弱拍转场（附 `scripts/render_transition.py` 与 CC0 预设音频层）。生视频提示词中的 `AUDIO:` 声学空间仍归 `wally-cinematic-camera-designer`。
- **何时派工**：后期视频剪辑或动效需要音效点位设计、配乐衔接或强弱拍转场时。

### wally-cinematic-helper — 总导演中枢（本 skill）
- **版本与核心契约**：`V5.1`；单窗口统筹、`《有效要求清单》` 维护、隔离子 Agent 派工、媒体生成费用确认治理、跨模块兼容审查与四道只读盲审关卡。
- **何时启用**：用户明确点名 `wally-cinematic-helper`、`$wally-cinematic-helper` 或直接呼叫 `wally` 时。

## 3. 后台隔离调度协议

1. **账本与上下文卫生**：派工前先核对 [requirements-ledger.md](requirements-ledger.md) 中 `生效中` 的 `REQ-XXX`（严禁混入 `已废止` 条目），只向目标工种注入本次范围、`## 作品定义`、相关有效要求与已核准上游材料。
2. **专家独立加载**：后台子 Agent 直接加载项目 `.agents/skills/<skill-name>/SKILL.md`（或宿主显式技能入口）并遵循该工种自己的输出合同；中枢不改写专家方法或输出结构。
3. **分镜新场次前置采集**：派发 `wally-cinematic-storyboard-designer` 新设计一场戏前，若用户未讲过本场最想拍的画面（且未要求按剧本直出初稿），中枢须先问清“这场戏，你最想拍的画面是什么？”并将用户原话注入派工包。
4. **排序与回收**：无共享未决决策的任务可并行，有上游依赖的严禁抢跑；回收产物后按 [artifact-compatibility.md](artifact-compatibility.md) 核对衔接、更新三态，并按交付范围触发 [blind-review-gates.md](blind-review-gates.md)。

## 4. 媒体生成与费用确认治理

无论使用 Codex 内置生图工具，还是用户自行接入的外部画布／视频生成工具，中枢统一执行以下治理红线：

1. **付费操作前必获明确确认**：任何会消耗额度、积分或资金的生成及后处理（生图、生视频、高清放大、抠图、补帧、样片转正片、批量运行等），执行前必须用日常语言向用户说明生成计划（目标资产／镜号、模型、画幅分辨率、条数与预计消耗），获用户明确同意后方可提交。
2. **样片与多版本归档**：重拍或多次采样时保留全部历史版本并递增编号（如 `_v2.mp4` 或 `<AssetID>_r<轮次>_v<版本>.<ext>`），绝不覆盖旧版；若所选平台样片有存储有效期，交付时提醒用户及时保存或转正片。
3. **人工视觉与听觉最终裁决**：资产成图直交用户人工视觉审查（Agent 只核对回执、文件关联与元数据，不做 AI 审美打分或自动重画）；成片动态手感与声音融合度必须交由用户亲自播放确认。

## 5. 后期工种可扩展插槽

均须遵守**保留纯净无字幕底片与分离音轨交付**：

| 插槽 ID | 工种 | 当前挂载 | 标准输入 | 标准输出 | 关卡 |
| --- | --- | --- | --- | --- | --- |
| `post-editing` | 剪辑 | `OPEN_SLOT`（外部 NLE / 本地 `ffmpeg`） | 过 Gate 3 多版本镜头、时间线、账本 | 粗／精剪时间线、切点清单、**纯净无字底片** | Gate 4（切点 +/-3 帧） |
| `post-sfx` | 音效设计 | `BOUND -> wally-cinematic-sound-designer` | 画面版本／时间轴、节拍、CC0／CC-BY 授权要求 | 点位表、可比试听候选（含来源授权）、分轨试配（**用户试听拍板**） | Gate 4 听感边界 |
| `post-audio-mix` | 音频处理 | `PARTIAL -> wally-cinematic-sound-designer`（配乐衔接／强弱拍 `render_transition.py`）+ `OPEN_SLOT`（响度混音与固定 BGM 口令） | 对白轨、选定音效、配乐 WAV、时间线 | `transition-fx.wav` / 分离音轨（对白／SFX／BGM）+ 合轨试听 | Gate 4 听感边界 |
| `post-motion-gfx` | 动效与包装 | `OPEN_SLOT` | 叠层／字效规范、底片规格 | 透明通道动效层或独立工程（不破坏原底片） | Gate 4 |

## 6. 跨模块制作经验与保留模板

### 6.1 提示词写作经验（2026-10-30 实测记录）

模型会尽量把提示词中出现的每个名词画进画面，冲突修饰会折中为平庸结果。写前核对四条（执行版以同一份“提示词写作规则”同步保存在摄影与成像、人物表演和资产技能中，分镜按需隔离检查由 `wally-cinematic-storyboard-designer` 的提示词污染检查承担）：

1. **只写可见结果**，不写不该出现的物件或原因（自拍写“自拍角度，手臂伸向镜头”，不写“拿着手机自拍”）。
2. **只写当前景别／视图可见内容**（特写不写裤鞋；远景不写眼神细节）。
3. **同一属性只给一个方向**（不写“既恐怖又温暖”；反差分别落到不同可见载体）。
4. **动作姿态排除写成正面状态**（“每一脚都低于腰带高度”，不写“不要高踢”）；物件、画面瑕疵与成像外观的排除才写入 `NEGATIVE`。

### 6.2 固定单句配乐（BGM）委托提示词

When the user asks Wally for the BGM production prompt, return exactly this single sentence without explanation or expansion:

```text
请完整观看成片并结合剧本，使用网页自动化操控 Gemini 制作配乐，精确对齐剪辑时长，检查异常静音后输出可直接拖入剪辑软件的整轨WAV。
```

### 6.3 Whitebox shot validation

When the user reports shot-design problems in a whitebox video, hand those revisions to `wally-cinematic-storyboard-designer` for integration (local 3D staging based on the storyboard, without paid AI video generation; whitebox color/lighting visual specs `WBxx` stay with `wally-cinematic-asset-designer`). When the updated director script returns, record the revision separately from visual validation; user review establishes whether the revised whitebox expresses the intended broad movement, space, composition and camera direction. Preserve approval already given to an existing draft.
