"""Standard-library contract regressions for the wally-cinematic-skills collection."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib


REPO = Path(__file__).resolve().parents[1]


class SkillContractTests(unittest.TestCase):
    def read(self, relative: str) -> str:
        return (REPO / relative).read_text(encoding="utf-8")

    def test_screenplay_v2_four_format_routes_and_dialogue_triggers(self) -> None:
        skill = self.read("wally-cinematic-screenplay-writer/SKILL.md")
        self.assertIn("references/development-workflow.md", skill)
        skill += "\n" + self.read("wally-cinematic-screenplay-writer/references/development-workflow.md")
        frontmatter = re.match(r"\A---\n(.*?)\n---\n", skill, re.DOTALL)
        self.assertIsNotNone(frontmatter)
        self.assertIn(
            "wally-cinematic-screenplay-writer@2026-10-30-v2.4-performance-camera-handoff",
            skill,
        )
        for phrase in ("原创对白", "台词写作", "对白改写", "对白诊断"):
            self.assertIn(phrase, frontmatter.group(1))
        self.assertTrue(any(label in skill for label in ("四格式", "四种格式")))
        for pattern in (
            r"(?:概念超短片.{0,40}1\s*[-–]\s*3\s*分钟|1\s*[-–]\s*3\s*分钟.{0,40}概念超短片)",
            r"(?:叙事短片.{0,40}5\s*[-–]\s*10\s*分钟|5\s*[-–]\s*10\s*分钟.{0,40}叙事短片)",
            r"(?:长片.{0,20}90(?:\s*[-–]\s*100)?\s*分钟|90(?:\s*[-–]\s*100)?\s*分钟.{0,20}长片)",
            r"(?:剧集.{0,40}(?:连续剧|多集内容)|多集剧集)",
        ):
            self.assertRegex(skill, pattern)
        for phrase in (
            "四种格式是创作方法路由",
            "实际体量偏离默认值",
            "已有材料的定向对白",
        ):
            self.assertIn(phrase, skill)

        tree = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted((REPO / "wally-cinematic-screenplay-writer").rglob("*.md"))
        )
        self.assertNotIn("叙事超短片", tree)

        clarification_contexts = [
            skill[max(0, match.start() - 100):match.end() + 320]
            for match in re.finditer("完整叙事", skill)
        ]
        self.assertTrue(
            any(
                re.search(r"1\s*[-–]\s*3\s*分钟", context)
                and re.search(r"3\s*[-–]\s*5\s*分钟", context)
                and "概念超短片" in context
                and re.search(r"5\s*[-–]\s*10\s*分钟", context)
                and any(word in context for word in ("确认", "澄清", "选择", "询问", "问"))
                for context in clarification_contexts
            )
        )

    def test_screenplay_narrative_eight_steps_and_concept_three_step_exception(self) -> None:
        skill = self.read("wally-cinematic-screenplay-writer/SKILL.md")
        self.assertIn("references/development-workflow.md", skill)
        skill += "\n" + self.read("wally-cinematic-screenplay-writer/references/development-workflow.md")
        canonical = re.search(
            r"(?ms)^#{2,3} (?:(?:叙事类)?通用八步流程|Workflow)\s*\n(?P<body>.*?)(?=^#{2,3} |^---\s*$|\Z)",
            skill,
        )
        self.assertIsNotNone(canonical)
        parsed_names = []
        for raw_name in re.findall(r"(?m)^[1-8]\.\s+(.+)$", canonical.group("body")):
            bold_name = re.match(r"\*\*(.+?)\*\*", raw_name)
            parsed_names.append(
                bold_name.group(1) if bold_name else raw_name.split(" —", 1)[0].strip()
            )
        canonical_names = tuple(parsed_names)
        expected = (
            "破题与核心动作",
            "梗概草稿",
            "人物深度与弧光",
            "前史与世界观",
            "结构大纲",
            "场景拆解",
            "场景写作",
            "剧本医生",
        )
        self.assertEqual(canonical_names, expected)
        for phrase in (
            "### 八步基础交付合同",
            "目标 → 阻碍 → 结果或失败代价",
            "用户要求改写时同时给可直接替换的改写稿",
        ):
            self.assertIn(phrase, skill)

        short = self.read("wally-cinematic-screenplay-writer/references/format-short.md")
        short_names = tuple(
            re.findall(r"(?m)^### 第[一二三四五六七八]步：(.+)$", short)
        )
        self.assertEqual(short_names, expected)
        for phrase in (
            "用户要求改写时",
            "可直接替换的改写稿",
            "不回滚范围外已通过的决定",
            "定向任务只检本轮范围及必要上下文",
            "该步未全部完成时",
        ):
            self.assertIn(phrase, short)

        series = self.read("wally-cinematic-screenplay-writer/references/format-series.md")
        for heading in (
            "## 阶段 A：季度规划",
            "## 阶段 B：分集大纲",
            "## 阶段 C：逐集剧本（通用八步流程）",
        ):
            self.assertIn(heading, series)
        self.assertIn("配置不是独立审批阶段", series)
        self.assertIn("逐集进入 [开发细则](development-workflow.md) 的八步基础交付合同，并叠加以下剧集单集要求", series)
        for phrase in (
            "引用并确认阶段 B 中本集 Logline 与结构概要",
            "引用并确认阶段 A 前史",
            "步骤 2 与步骤 4 默认直接引用并确认阶段 B／阶段 A 既有产物",
            "定向任务只检本轮范围与必要连续性",
            "分步开发中每约 6 场可为一交付批次",
        ):
            self.assertIn(phrase, series)

        feature = self.read("wally-cinematic-screenplay-writer/references/format-feature.md")
        self.assertNotIn("format-short.md", feature)
        self.assertIn("定向对白、旁白、场景或结构任务只执行本轮范围及必要上下文中的适用项", feature)
        self.assertIn("全部通过后再进第八步", feature)

        concept = self.read("wally-cinematic-screenplay-writer/references/format-ultrashort.md")
        what_if_workflow = concept.split("## What-If工作流", 1)[-1].split("## Part B", 1)[0]
        concept_steps = tuple(
            re.findall(r"(?m)^### What-If 第[一二三]步：(.+)$", what_if_workflow)
        )
        self.assertEqual(concept_steps, ("概念锻造", "结构与视听设计", "全片剧本"))
        how_to_workflow = concept.split("## How-to-Tell工作流", 1)[-1].split("## Part C", 1)[0]
        how_to_steps = tuple(
            re.findall(r"(?m)^### How-to-Tell 第[一二三]步：(.+)$", how_to_workflow)
        )
        self.assertEqual(how_to_steps, ("形式发现", "结构与视听设计", "全片剧本"))
        self.assertIn("不套用 What-If 的 A–E 结构", how_to_workflow)
        self.assertIn("不强制设 What-If 式翻转", how_to_workflow)
        self.assertIn(
            "所有“3分钟”与“1-3分钟”检查均改用作品定义中的真实目标时长",
            concept,
        )
        self.assertIn("按作品定义中的真实目标时长等比调整", short)
        self.assertIsNotNone(
            re.search(r"概念超短片.{0,100}三步|三步.{0,100}概念超短片", skill, re.DOTALL)
        )

        tree = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted((REPO / "wally-cinematic-screenplay-writer").rglob("*.md"))
        )
        for phrase in (
            "结构大纲（第三步）",
            "剧本写作（第五步）",
            "场景拆解（第四步）",
            "短片第二步（人物深度）",
            "长片第四步（场景拆解）",
            "长片第三步（结构大纲）",
            "逐集进入六步工作流",
            "完整六步工作流",
        ):
            self.assertNotIn(phrase, tree)

    def test_screenplay_current_stage_work_definition_dialogue_owner_and_single_menu(self) -> None:
        skill = self.read("wally-cinematic-screenplay-writer/SKILL.md")
        self.assertIn("references/development-workflow.md", skill)
        skill += "\n" + self.read("wally-cinematic-screenplay-writer/references/development-workflow.md")
        self.assertIn("已有材料", skill)
        self.assertTrue(
            any(
                phrase in skill
                for phrase in ("最新可用", "当前可用", "匹配步骤", "当前阶段")
            )
        )
        for phrase in (
            "自检只覆盖当前步骤、用户本轮范围及其必要上下文",
            "该步尚未完成时",
            "锁定只作用于本轮明确交付的范围",
            "无需完整格式路由的独立定向对白",
        ):
            self.assertIn(phrase, skill)
        checkpoints = self.read("wally-cinematic-screenplay-writer/references/memory-checkpoints.md")
        self.assertIn("并非内容审批或锁定", checkpoints)

        self.assertIn("## 作品定义", skill)
        for field in (
            "作品形态：",
            "目标体量：",
            "题材类型：",
            "商业属性 / 内容功能：",
            "叙事方式：",
            "视听定位：",
        ):
            self.assertIn(field, skill)
        self.assertIn("题材类别自动当成视听定位", skill)

        self.assertIn("wally-cinematic-performance-designer", skill)
        self.assertIn("wally-cinematic-camera-designer", skill)
        self.assertIn("已批准", skill)

        intermediate_menu = (
            "[通过]：接受当前交付并继续\n"
            "[修改]：留在当前步骤修改\n"
            "[自检]：查看当前步骤检查结果"
        )
        final_menu = (
            "[通过并锁定]：完成并锁定当前交付范围\n"
            "[修改]：继续精修当前交付范围\n"
            "[自检]：查看当前步骤检查结果"
        )
        self.assertEqual(skill.count(intermediate_menu), 1)
        self.assertEqual(skill.count(final_menu), 1)
        self.assertNotIn("[通过]：进入下一步", skill)
        self.assertNotIn("[通过并锁定]：完成并锁定当前剧本", skill)

        references = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted((REPO / "wally-cinematic-screenplay-writer/references").glob("*.md"))
            if path.name != "development-workflow.md"
        )
        for phrase in (
            "请选择：回复",
            '请回复"通过"',
            "请回复“通过”",
            "进入[自检环节]",
            "[通过并锁定]",
        ):
            self.assertNotIn(phrase, references)

    def test_storyboard_open_input_svg_and_whitebox_routes(self) -> None:
        skill = self.read("wally-cinematic-storyboard-designer/SKILL.md")
        svg = self.read("wally-cinematic-storyboard-designer/references/scene-layout-svg-rules.md")
        tree = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted((REPO / "wally-cinematic-storyboard-designer").rglob("*.md"))
        )
        for phrase in ("分场剧本", "表格", "图片", "局部产物", "冲突草稿"):
            self.assertIn(phrase, skill)
        for phrase in (
            "严格使用显式源场景。",
            "只呈现初始状态。",
            "仅包含有效交互元素与必要空间锚点。",
            "保持真实俯视几何与朝向。",
        ):
            self.assertIn(phrase, svg)
        self.assertNotIn("READY_FOR_FIXED_STORYBOARD_PROMPT", tree)
        self.assertNotIn("handoff-to-storyboard.md", tree)
        self.assertIsNone(
            re.search(r"(?i)full[- ]chain|WAITING_FOR_|## Output gates", tree)
        )
        self.assertIn("分镜脚本、白模视频、场景布局与提示词检查可分别取用", skill)
        self.assertIn("wally-cinematic-storyboard-designer@2026-10-24-v4.1-on-demand-tools", skill)
        self.assertIn("scene layout", self.read("wally-cinematic-storyboard-designer/agents/openai.yaml"))
        for forbidden_sb in (
            "测试层",
            "wally-" + "action-designer",
            "wally-cinematic-" + "action-designer",
            "/Applications" + "/Blender",
            "即梦",
            "wally-helper",
            "wally-cinematic-helper",
        ):
            self.assertNotIn(forbidden_sb, tree)
        director_contract = self.read(
            "wally-cinematic-storyboard-designer/references/director-script-output-contract.md"
        )
        self.assertIn(
            "当源剧本包含 `## 作品定义` 区块时，将其逐字复制到完整分镜脚本中",
            director_contract,
        )
        self.assertIn("## 作品定义", director_contract)
        self.assertIn("## 定向修订", director_contract)
        self.assertIn("## 镜头格式", director_contract)
        self.assertIn("## 画面内容合同", director_contract)
        self.assertIn(
            "默认只写一个主要主体和一个核心可见动作或状态",
            director_contract,
        )
        self.assertIn("前景、背景和道具都不是必填项", director_contract)
        self.assertIn(
            "把心理、象征、关系解释、剧情意义和镜头理由留在 `任务`",
            director_contract,
        )
        for retired in (
            "templates/storyboard-prompt-template.md",
            "templates/shot-table-prompt-template.md",
            "references/chatgpt-web-visual-test-workflow.md",
            "references/paginated-review.md",
            "scripts/visual_test_pipeline.py",
            "tests/test_visual_test_pipeline.py",
            "references/visual-optimization-rules.md",
            "references/storyboard-design.md",
            "references/storyboard-review.md",
            "references/main-shot-adjudication.md",
            "references/continuity-validation-rules.md",
            "references/ai-video-composition-rules.md",
            "references/storyboard-style-contract.md",
        ):
            self.assertFalse(
                (REPO / "wally-cinematic-storyboard-designer" / retired).exists(),
                retired,
            )
        for phrase in (
            "visual-optimization-rules.md",
            "storyboard-design.md",
            "storyboard-review.md",
            "main-shot-adjudication.md",
            "continuity-validation-rules.md",
            "ai-video-composition-rules.md",
            "storyboard-style-contract.md",
        ):
            self.assertNotIn(phrase, tree)

    def test_helper_routes_storyboard_revisions_to_the_storyboard_specialist(self) -> None:
        helper = self.read("wally-cinematic-helper/SKILL.md")
        workflow = self.read("wally-cinematic-helper/references/workflow-guide.md")
        gates = self.read("wally-cinematic-helper/references/blind-review-gates.md")
        ledger = self.read("wally-cinematic-helper/references/requirements-ledger.md")
        fallback = self.read("wally-cinematic-helper/references/fallback-advisor-mode.md")
        self.assertIn(
            "wally-cinematic-helper@2026-12-14-v5.1-director-hub",
            helper,
        )
        self.assertIn(
            "hand those revisions to `wally-cinematic-storyboard-designer` for integration",
            workflow,
        )
        self.assertIn(
            "When the updated director script returns",
            workflow,
        )
        self.assertIn(
            "Do not author or revise any specialist product.",
            helper,
        )
        self.assertNotIn("integrate every named shot-design revision", workflow)
        for token in ("Gate 1", "Gate 2", "Gate 3", "Gate 4", "裁坏帧", "后期修", "改稿重拍且保留旧版"):
            self.assertIn(token, gates)
        self.assertIn("《有效要求清单》", ledger)
        self.assertIn("Fallback Advisor Mode", fallback)
        self.assertFalse((REPO / "wally-cinematic-helper/references/sync-provenance.md").exists())

    def test_prop_state_contract(self) -> None:
        state = self.read("wally-cinematic-asset-designer/types/pxx-state.md")
        labels = (
            "**参考绑定**", "**目标状态**", "**状态变化**",
            "**保持不变**", "**材质与物理表现**",
        )
        positions = [state.index(label) for label in labels]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("缺图时指出缺失并停止", state)
        self.assertIn("仅在用户明确要求草案", state)
        self.assertIn("画面只呈现一个目标状态", state)
        self.assertIn("每个目标状态单做一张主视图", state)

    def test_asset_v317_layout_boards_and_ids(self) -> None:
        asset_root = REPO / "wally-cinematic-asset-designer"
        self.assertFalse((asset_root / "templates/dynamic-character-reference-10s 2.txt").exists())
        for empty_dir in ("examples", "scripts", "tests"):
            self.assertFalse((asset_root / empty_dir).exists(), empty_dir)

        for board in ("assets/cxx-layout-board.png", "assets/pxx-layout-board.png"):
            data = (asset_root / board).read_bytes()
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n", board)
            pos = 8
            dims = None
            while pos < len(data):
                length = struct.unpack(">I", data[pos : pos + 4])[0]
                ctype = data[pos + 4 : pos + 8]
                chunk = data[pos + 8 : pos + 8 + length]
                crc = struct.unpack(">I", data[pos + 8 + length : pos + 12 + length])[0]
                self.assertEqual(zlib.crc32(ctype + chunk) & 0xFFFFFFFF, crc, f"{board} {ctype}")
                if ctype == b"IHDR":
                    dims = struct.unpack(">II", chunk[:8])
                pos += 12 + length
            self.assertEqual(dims, (1600, 900), board)

        cxx_svg = self.read("wally-cinematic-asset-designer/assets/cxx-layout-board.svg")
        self.assertIn("xmlns:xlink=", cxx_svg)
        self.assertIn("xlink:href=", cxx_svg)
        self.assertIn("references/codex-image-generation.md", cxx_svg)
        self.assertIn("完整带头正面全身", cxx_svg)
        for retired in ("颈部裁切", "颈部水平裁切", "无头正面"):
            self.assertNotIn(retired, cxx_svg)

        cxx_md = self.read("wally-cinematic-asset-designer/types/cxx.md")
        self.assertIn("左栏为完整带头的正面全身视图", cxx_md)
        self.assertIn("两栏的头顶、肩线／领口与双脚鞋底分别对齐", cxx_md)
        for retired in ("颈部裁切", "颈部水平裁切", "无头正面", "左栏露头", "左栏露出头部"):
            self.assertNotIn(retired, cxx_md)

        dyn_md = self.read("wally-cinematic-asset-designer/types/dynamic-character-video.md")
        dyn_tpl = self.read("wally-cinematic-asset-designer/templates/dynamic-character-reference-10s.txt")
        for retired in ("颈部裁切", "无头正面"):
            self.assertNotIn(retired, dyn_md)
            self.assertNotIn(retired, dyn_tpl)

        pxx_svg = self.read("wally-cinematic-asset-designer/assets/pxx-layout-board.svg")
        self.assertIn("references/codex-image-generation.md", pxx_svg)

        skill = self.read("wally-cinematic-asset-designer/SKILL.md")
        contracts = self.read("wally-cinematic-asset-designer/references/contracts.md")
        exec_doc = self.read("wally-cinematic-asset-designer/references/codex-image-generation.md")
        sxx = self.read("wally-cinematic-asset-designer/types/sxx.md")
        self.assertIn("wally-cinematic-asset-designer@2026-12-03-v3.17-cxx-full-head-layout", skill)
        for token in ("Cxx-ref", "WBxx"):
            self.assertIn(token, skill)
            self.assertIn(token, contracts)
        self.assertIn("<AssetID>_r<轮次>_v<版本>.<ext>", exec_doc)
        self.assertIn("NEGATIVE", sxx)
        self.assertIn("color", sxx)

    def test_two_split_action_skills_and_sync_invariants(self) -> None:
        for split_dir in ("wally-cinematic-camera-designer", "wally-cinematic-performance-designer"):
            self.assertTrue((REPO / split_dir).is_dir(), split_dir)
        for retired_dir in (
            "wally-" + "action-designer",
            "wally-cinematic-" + "action-designer",
            "higgsfield-" + "fight-scene",
            "wally-cinematic-" + "fight-scene",
        ):
            self.assertFalse((REPO / retired_dir).exists(), retired_dir)

        camera_skill = self.read("wally-cinematic-camera-designer/SKILL.md")
        for token in ("作品定义", "wally-cinematic-storyboard-designer", "wally-cinematic-sound-designer", "白模预演视频"):
            self.assertIn(token, camera_skill)

        perf_skill = self.read("wally-cinematic-performance-designer/SKILL.md")
        self.assertIn("作品定义", perf_skill)

        troubleshooting = self.read("wally-cinematic-camera-designer/references/camera-troubleshooting.md")
        self.assertNotIn("对应视角素材", troubleshooting)
        self.assertIn("裁坏帧 → 后期修 → 改稿重拍且保留旧版", troubleshooting)
        self.assertIn("wally-cinematic-asset-designer", troubleshooting)

        review = self.read("wally-cinematic-camera-designer/references/review.md")
        self.assertIn("裁坏帧 → 后期修 → 改稿重拍且保留旧版", review)

        contract = self.read("wally-cinematic-camera-designer/references/contract.md")
        self.assertIn("**按需与零预设原则**", contract)
        self.assertIn("WBxx", contract)
        self.assertIn("THE SHOT（本镜质感与反应）", contract)
        self.assertIn("仅在剧情或用户明确要求时写入", contract)
        for deprecated in ("MEGA-REAL", "NOBODY can tell", "colour negative", "不写汗液、汗湿描写"):
            self.assertNotIn(deprecated, contract)

        synced_groups = {
            "references/granularity.md": ("wally-cinematic-camera-designer", "wally-cinematic-performance-designer"),
            "references/spoken-line.md": ("wally-cinematic-camera-designer", "wally-cinematic-performance-designer"),
            "references/prompt-writing-rules.md": (
                "wally-cinematic-camera-designer",
                "wally-cinematic-performance-designer",
                "wally-cinematic-asset-designer",
            ),
        }
        for rel, owners in synced_groups.items():
            hashes = {
                hashlib.sha256((REPO / owner / rel).read_bytes()).hexdigest()
                for owner in owners
            }
            self.assertEqual(len(hashes), 1, f"{rel} out of sync across {owners}")

    def test_visual_evidence_owner_sources_and_json_boundaries(self) -> None:
        skill = self.read("wally-cinematic-visual-style-extractor/SKILL.md")
        templates = self.read(
            "wally-cinematic-visual-style-extractor/references/style-extraction-templates.md"
        )
        for phrase in (
            "static assets",
            "shot sequences",
            "dialogue, audio",
            "final image/video prompts",
        ):
            self.assertIn(phrase, skill)
        for present in (
            "wally-cinematic-camera-designer",
            "wally-cinematic-performance-designer",
            "wally-cinematic-sound-designer",
            "THE SHOT:",
        ):
            self.assertIn(present, skill)
        for forbidden_vs in (
            "wally-" + "action-designer",
            "wally-cinematic-" + "action-designer",
            "higgsfield-" + "fight-scene",
            "wally-cinematic-" + "fight-scene",
            "HYPER-REAL CAPTURE",
            "Director-General Hub",
        ):
            self.assertNotIn(forbidden_vs, skill)
        analysis = templates.split("## Analysis Card", 1)[1].split("## Three-Stage Brief", 1)[0]
        block = re.findall(r"```text\n(.*?)```", analysis, re.DOTALL)[0]
        self.assertEqual(len(re.findall(r"(?m)^Evidence strength:\s*$", block)), 1)
        self.assertIn("Canonical match: none confirmed", templates)
        self.assertIn('"term": "<canonical or supporting established term>"', templates)
        self.assertIn('"camera": "<user-supplied camera value, or reusable placeholder>"', templates)
        self.assertNotIn("repeated style tendency", templates)

    def test_sound_designer_entry_assets_and_helper_route(self) -> None:
        skill = self.read("wally-cinematic-sound-designer/SKILL.md")
        transition = self.read("wally-cinematic-sound-designer/references/music-transition.md")
        policy = self.read("wally-cinematic-sound-designer/agents/openai.yaml")
        helper = self.read("wally-cinematic-helper/SKILL.md")
        workflow = self.read("wally-cinematic-helper/references/workflow-guide.md")
        compat = self.read("wally-cinematic-helper/references/artifact-compatibility.md")
        self.assertIn("wally-cinematic-sound-designer@2026-11-29-v1.0-post-sfx-transition", skill)
        self.assertIn("wally-cinematic-camera-designer", skill)
        self.assertIn("allow_implicit_invocation: false", policy)
        self.assertTrue((REPO / "wally-cinematic-sound-designer/scripts/render_transition.py").is_file())
        for asset in (
            "01_Riser.flac",
            "02_Gate_Hit.flac",
            "03_Short_Tail.flac",
            "04_Windy_Swish.flac",
            "05_Wind_Chimes.flac",
            "SOURCES.md",
        ):
            self.assertTrue((REPO / "wally-cinematic-sound-designer/assets/music-transition" / asset).is_file(), asset)
        for leak in ("Skill " + "Library", "skill-" + "library", "skill_" + "root", "`" + "sound" + "`"):
            self.assertNotIn(leak, skill)
            self.assertNotIn(leak, transition)
        self.assertIsNone(re.search(r"(?<!wally-)(?<!wally-cinematic-)" + "sound" + r"-design\b", skill + "\n" + transition))
        self.assertIn("wally-cinematic-sound-designer", helper)
        self.assertIn("### wally-cinematic-sound-designer", workflow)
        self.assertIn("wally-cinematic-sound-designer", compat)

    def test_render_transition_cli_and_smoke_render(self) -> None:
        script = REPO / "wally-cinematic-sound-designer/scripts/render_transition.py"
        help_proc = subprocess.run(
            [sys.executable, "-B", str(script), "--help"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(help_proc.returncode, 0, help_proc.stderr)
        self.assertIn("--cut", help_proc.stdout)
        self.assertIn("--beat", help_proc.stdout)

        conflict_proc = subprocess.run(
            [sys.executable, "-B", str(script), "--cut", "2.7", "--beat", "2.7", "--output-dir", "unused"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(conflict_proc.returncode, 0)

        if shutil.which("ffmpeg") is None:
            self.skipTest("ffmpeg is not installed in PATH")

        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = Path(tmpdir) / "beat-out"
            render_proc = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(script),
                    "--beat",
                    "2.7",
                    "--duration",
                    "6",
                    "--omit",
                    "hit",
                    "--output-dir",
                    str(out_dir),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(render_proc.returncode, 0, render_proc.stderr)
            wav_path = out_dir / "transition-fx.wav"
            meta_path = out_dir / "transition.json"
            self.assertTrue(wav_path.is_file())
            self.assertGreater(wav_path.stat().st_size, 44)
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            self.assertEqual(meta["beat_anchor_sec"], 2.7)
            self.assertEqual(meta["layers"], ["riser", "tail", "wind", "chimes"])

    def test_public_safety_no_personal_leaks(self) -> None:
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                str(REPO / "scripts/validate_wally_cinematic_skills.py"),
                "--skills-root",
                str(REPO),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("PASS: 9 wally-cinematic-skills healthy", proc.stdout)


if __name__ == "__main__":
    unittest.main()
