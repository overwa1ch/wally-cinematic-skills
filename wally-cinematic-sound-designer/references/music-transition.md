# 音乐衔接与强弱拍处理

先根据用户的目标选择用法。沿用已选的音乐、画面切点和现场声。

## 两段音乐的衔接

要换配乐时，看片并试听两段音乐，分别找旧段适合收束的位置和新段适合进入的乐句。结合音色、速度和氛围决定交接怎么听。风格反差大、需要一下收住时，可以让旧曲先停，让短重音和余音跨过空档，再进新曲。约 0.5 秒可作试听起点，实际间隔跟随画面、对白和下一段音乐的起势。

## 音乐的强弱拍衔接

要处理节拍关系时，先在音乐里找实际的强拍、弱拍和重音，标明前一个动作或节奏落在哪里、后一个拍子从哪里接。这个用法可以在同一首音乐里使用。按需要让渐强或短重音对准选中的拍点，把尾音和音量调到后续拍点仍然清楚。已有鼓点或动作声能当落点时，可只补需要的起势或尾音。叠轨时沿原有拍位处理。需要重剪乐句时，以画面和用户要的节奏为准。

同一个转场里两种任务都发生时，先确定两段音乐的交接，再用实际拍点细调音效的位置。

## 可选音效层

- 渐强（`riser`）提前开始，峰值对齐选中的落点。
- 短重音（`hit`）点出落点，短尾音（`tail`）在落点之后收住。
- 风声（`wind`）跨过落点，风铃（`chimes`）从落点后延续。翻页、脚步或对白承担过渡时，降低会遮住它们的音效。

## 本地执行

使用 [渲染脚本](../scripts/render_transition.py)，需要 Python 3 和 FFmpeg。按当前仓库或项目中 `wally-cinematic-sound-designer` 安装目录拼出脚本绝对路径直接运行，无需切换到技能目录（脚本会自动从自身位置定位素材）。`--cut` 与 `--beat` 互斥，且 `--cut`、`--entry`、`--beat`、`--duration` 都使用**输出音频的本地秒数**（须满足 `0 < cut <= entry < duration` 或 `0 < beat < duration`）。处理截段时，先从成片时间码减去截段起点。用 `--help` 查看全部参数；`--output-dir` 须指向项目内尚不存在的路径（脚本会自动创建，目录已存在会报错；勿输出到技能目录）。

- **音乐衔接**用 `--cut` 和可选的 `--entry`（默认 `--cut + 0.5` 秒，允许 `cut == entry` 无空档），分别标出旧曲停拍点和新曲入口。未提供 `--music-a`、`--music-b` 时，`--entry` 仅校验 `0 < cut <= entry < duration` 区间并写入 `transition.json` 的 `new_music_entry_sec`，不会改变 `transition-fx.wav`（音效层始终以 `--cut` 为锚点）。成对提供 `--music-a`、`--music-b` 可另渲染 `music-with-transition.wav`；此时可用 `--music-a-start`（旧曲在输出 0 秒对应的源时间）、`--music-b-start`（新曲在 `--entry` 对应的源时间）及 `--music-a-gain-db`、`--music-b-gain-db` 调整起点与电平。两曲素材须覆盖各自的输出区间。同时提供两段配乐时，加 `--compare` 可另输出相同切点与间隔、但不叠加转场音效的对比版 `music-direct.wav`。
- **强弱拍衔接**用 `--beat` 把音效对准选中的拍点（不可与 `--entry`、`--music-a*`、`--music-b*`、`--compare` 同用）。脚本输出独立音效，叠到正在使用的音乐下方，或沿用项目混音调整各层时间和电平。

```bash
python3 <path/to/wally-cinematic-sound-designer>/scripts/render_transition.py --cut 2.7 --entry 3.3 --duration 6 \
  --output-dir /absolute/path/to/review/music-handoff
python3 <path/to/wally-cinematic-sound-designer>/scripts/render_transition.py --beat 2.7 --duration 6 --omit hit --omit chimes \
  --output-dir /absolute/path/to/review/beat-transition
```

两种用法都生成 `transition-fx.wav`（48 kHz 立体声，预设窗口为落点前后各 2.5 秒）和 `transition.json`（记录时间点、采样数、保留层、预设窗口前后裁切秒数及各输出采样峰值）。两种用法均可重复传 `--omit <层名>`（`riser`/`hit`/`tail`/`wind`/`chimes`，至少保留一层）排除不需要的层，并用 `--fx-gain-db` 调整整组音效的电平。合成成片时把音效或音乐分轨接回项目原有混音，保留可用的对白、环境和动作声。原片只有合成音轨时，先确认旧配乐在新曲进入的区间如何处理。

试听时检查所选落点和后续拍子是否听得清，有对白或动作时也核对其可辨度。脚本输出浮点 WAV，记录采样峰值。总混接近或超过 0 dBFS 时先回调音轨电平，编码交付后复测成片响度和真实峰值。

教程和默认音效出处见 [素材来源](../assets/music-transition/SOURCES.md)。
