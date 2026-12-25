"""Standard-library contract regressions for the wally-cinematic-skills collection."""

from __future__ import annotations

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

        self.assertIn("wally-cinematic-video-prompt", skill)
        self.assertIn("沿用已定的对白和旁白原文", skill)
        self.assertIn("改动措辞时回到剧本", skill)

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

    def test_whitebox_routes_shot_design_to_video_prompt(self) -> None:
        self.assertFalse((REPO / "wally-cinematic-storyboard-designer").exists())
        self.assertFalse((REPO / "wally-storyboard-designer").exists())

        asset_skill = self.read("wally-cinematic-asset-designer/SKILL.md")
        asset_policy = self.read("wally-cinematic-asset-designer/agents/openai.yaml")
        whitebox = self.read("wally-cinematic-asset-designer/types/whitebox-video.md")
        wb_script = self.read("wally-cinematic-asset-designer/scripts/whitebox.py")
        self.assertIn("wally-cinematic-asset-designer@2026-12-25-v3.19-asset-toolbox", asset_skill)
        for policy_token in ("voice references", "dynamic character/prop references", "local 3D whitebox previs videos"):
            self.assertIn(policy_token, asset_policy)
        for phrase in (
            "普通走位每人一个圆柱表示身体，一个球表示头部",
            "关键人物各用不同纯色，同一人跨镜同色",
            "本地用 Blender",
            "../scripts/whitebox.py",
            "Blocking(",
            "白模无音轨",
            "sxx.md",
            "pxx.md",
        ):
            self.assertIn(phrase, whitebox)
        self.assertIn("class Blocking:", wb_script)
        self.assertNotIn("skill_" + "root", wb_script)
        for forbidden_wb in (
            "/Applications" + "/Blender",
            "即梦",
            "wally-" + "storyboard-designer",
            "wally-cinematic-" + "storyboard-designer",
        ):
            self.assertNotIn(forbidden_wb, whitebox)

        self.assertNotIn("上游提交前盲审", whitebox)

    def test_director_can_write_and_review_without_another_skill(self) -> None:
        director = REPO / "wally-cinematic-helper"
        entry = (director / "SKILL.md").read_text(encoding="utf-8")
        for page in ("video-prompt", "production", "workflow-guide"):
            self.assertIn(f"(references/{page}.md)", entry)
            self.assertTrue((director / f"references/{page}.md").is_file())
        guide = (director / "references/video-prompt.md").read_text(encoding="utf-8")
        for term in ("按需选栏目", "局部修改沿用原稿格式", "只检查时", "越框", "过密", "画外声"):
            self.assertIn(term, guide)
        production = (director / "references/production.md").read_text(encoding="utf-8")
        for term in ("明确授权", "报价", "费用上限", "查询原任务", "带声音"):
            self.assertIn(term, production)
        for retired in ("blind-review-gates", "requirements-ledger", "artifact-compatibility",
                        "pollution-check", "fallback-advisor-mode", "sync-provenance"):
            self.assertFalse((director / f"references/{retired}.md").exists())
        self.assertNotIn("自动返工", entry)
        self.assertNotIn("有效要求清单", entry)

    def test_explicit_names_and_standalone_policies(self) -> None:
        displays = {
            "wally-cinematic-helper": "Wally",
            "wally-cinematic-video-prompt": "Wally 视频提示词",
            "wally-cinematic-camera-designer": "Wally Cinematic Camera Designer",
            "wally-cinematic-performance-designer": "Wally Cinematic Performance Designer",
        }
        for name, display in displays.items():
            with self.subTest(name=name):
                entry = self.read(name + "/SKILL.md")
                policy = self.read(name + "/agents/openai.yaml")
                self.assertIn("name: " + name + "\n", entry)
                self.assertIn("仅在用户点名", entry.split("---", 2)[1])
                self.assertIn(f'display_name: "{display}"', policy)
                self.assertIn("$" + name, policy)
                self.assertIn("allow_implicit_invocation: false", policy)

    def test_single_state_isolation_voxx_and_pxx_ref_contracts(self) -> None:
        asset_root = REPO / "wally-cinematic-asset-designer"
        self.assertFalse((asset_root / "types/pxx-state.md").exists())
        self.assertFalse((asset_root / "types/csxx.md").exists())
        self.assertFalse((asset_root / "references/codex-image-generation.md").exists())

        contracts = self.read("wally-cinematic-asset-designer/references/contracts.md")
        self.assertIn("单一状态图（新状态替代而非叠加基础图）", contracts)
        self.assertIn("均匀柔和的摄影棚参考光", contracts)

        revision = self.read("wally-cinematic-asset-designer/references/targeted-image-revision.md")
        self.assertIn("<主编号>_<状态>", revision)
        self.assertIn("原始选定图为输入单轮完成", revision)

        voxx = self.read("wally-cinematic-asset-designer/types/voxx.md")
        for phrase in ("12–20 秒", "纯净干声", "VOxx_r<轮次>_v<版本>.<ext>", "wally-cinematic-sound-designer"):
            self.assertIn(phrase, voxx)

        pxx_ref = self.read("wally-cinematic-asset-designer/types/pxx-ref.md")
        for phrase in ("**驱动方式**", "5–10 秒", "P01_damaged-ref", "无旁白人声"):
            self.assertIn(phrase, pxx_ref)

    def test_asset_v319_layout_board_and_four_categories(self) -> None:
        asset_root = REPO / "wally-cinematic-asset-designer"
        self.assertFalse((asset_root / "templates/dynamic-character-reference-10s 2.txt").exists())
        self.assertFalse((asset_root / "assets/pxx-layout-board.png").exists())
        self.assertFalse((asset_root / "assets/pxx-layout-board.svg").exists())
        for empty_dir in ("examples", "tests"):
            self.assertFalse((asset_root / empty_dir).exists(), empty_dir)

        data = (asset_root / "assets/cxx-layout-board.png").read_bytes()
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        pos = 8
        dims = None
        while pos < len(data):
            length = struct.unpack(">I", data[pos : pos + 4])[0]
            ctype = data[pos + 4 : pos + 8]
            chunk = data[pos + 8 : pos + 8 + length]
            crc = struct.unpack(">I", data[pos + 8 + length : pos + 12 + length])[0]
            self.assertEqual(zlib.crc32(ctype + chunk) & 0xFFFFFFFF, crc, f"cxx-layout-board.png {ctype}")
            if ctype == b"IHDR":
                dims = struct.unpack(">II", chunk[:8])
            pos += 12 + length
        self.assertEqual(dims, (1600, 900))

        cxx_svg = self.read("wally-cinematic-asset-designer/assets/cxx-layout-board.svg")
        self.assertIn("中性人台三栏布局参考底板", cxx_svg)
        self.assertIn("#555555", cxx_svg)
        self.assertNotIn("stroke-dasharray", cxx_svg)

        cxx_md = self.read("wally-cinematic-asset-designer/types/cxx.md")
        self.assertIn("从颈部中段水平裁切", cxx_md)
        self.assertIn("右栏肖像约占全图 25%–30%", cxx_md)
        self.assertIn("退回左栏完整带头正面全身", cxx_md)
        self.assertIn("分步合成路线", cxx_md)
        self.assertIn("一步直出路线", cxx_md)

        skill = self.read("wally-cinematic-asset-designer/SKILL.md")
        exec_doc = self.read("wally-cinematic-asset-designer/references/image-generation-execution.md")
        sxx = self.read("wally-cinematic-asset-designer/types/sxx.md")
        self.assertIn("wally-cinematic-asset-designer@2026-12-25-v3.19-asset-toolbox", skill)
        for token in ("### 角色与生物", "### 场景与空间", "### 道具", "### 场次预演与单帧", "VOxx", "Cxx-ref", "Pxx-ref", "WBxx"):
            self.assertIn(token, skill)
        self.assertIn("<主编号>[_<状态>][-ref]_r<轮次>_v<版本>.<ext>", exec_doc)
        self.assertIn("拆分锁布局路线", sxx)
        self.assertIn("一步直出路线", sxx)
        self.assertIn("NEGATIVE", sxx)
        self.assertIn("COLOR", sxx)

    def test_video_prompt_contract_and_fallbacks(self) -> None:
        for split_dir in ("wally-cinematic-camera-designer", "wally-cinematic-performance-designer"):
            self.assertTrue((REPO / split_dir).is_dir(), split_dir)
        for retired_dir in (
            "wally-" + "action-designer",
            "wally-cinematic-" + "action-designer",
            "higgsfield-" + "fight-scene",
            "wally-cinematic-" + "fight-scene",
            "wally-" + "storyboard-designer",
            "wally-cinematic-" + "storyboard-designer",
        ):
            self.assertFalse((REPO / retired_dir).exists(), retired_dir)

        entry = self.read("wally-cinematic-video-prompt/SKILL.md")
        for token in ("用户指定的格式优先", "只约束该镜", "时间精度", "保留当前版本", "提示词外指出差异"):
            self.assertIn(token, entry)
        self.assertNotIn("wally-cinematic-" + "storyboard-designer", entry)
        self.assertNotIn("完整档先交付设计说明", entry)
        fields = self.read("wally-cinematic-video-prompt/references/performance-fields.md")
        self.assertIn("已有明确要求时直接交稿", fields)
        self.assertIn("局部改表演保留机位、时间、光线与声音设计", fields)

        troubleshooting = self.read("wally-cinematic-video-prompt/references/camera-troubleshooting.md")
        self.assertNotIn("对应视角素材", troubleshooting)
        self.assertIn("裁坏帧 → 后期修 → 改稿重拍且保留旧版", troubleshooting)
        self.assertIn("wally-cinematic-asset-designer", troubleshooting)

        review = self.read("wally-cinematic-video-prompt/references/review.md")
        self.assertIn("裁坏帧 → 后期修 → 改稿重拍且保留旧版", review)

        contract = self.read("wally-cinematic-video-prompt/references/contract.md")
        self.assertIn("**按需与零预设原则**", contract)
        self.assertIn("WBxx", contract)
        self.assertIn("THE SHOT（本镜质感与反应）", contract)
        self.assertIn("仅在剧情或用户明确要求时写入", contract)
        for deprecated in ("MEGA-REAL", "NOBODY can tell", "colour negative", "不写汗液、汗湿描写"):
            self.assertNotIn(deprecated, contract)

        self.assertIn("沿用已确认的时间精度和帧边界", contract)
        self.assertIn("镜头专属参数仅在原本指定的镜头生效", contract)
        self.assertIn("`VOxx`", contract)
        self.assertIn("`Pxx-ref`", contract)
        self.assertIn("`<主编号>_<状态>`", contract)
        self.assertIn("单状态隔离", contract)
        self.assertNotIn("默认使用 2.39:1", contract)
        spoken = self.read("wally-cinematic-video-prompt/references/spoken-line.md")
        self.assertIn("`VOxx`", spoken)
        for term in ("跨切点对白", "画面切点", "听者反应", "交接道具", "单状态隔离", "`VOxx`"):
            self.assertIn(term, review)

    def test_standalone_packages_share_one_method(self) -> None:
        master = REPO / "wally-cinematic-video-prompt"
        director = REPO / "wally-cinematic-helper"
        guide = (director / "references/video-prompt.md").read_text(encoding="utf-8")
        entry = (master / "SKILL.md").read_text(encoding="utf-8")
        method = entry.split("Version: ", 1)[1].split("\n\n", 1)[1]
        self.assertEqual(guide.split("\n\n", 1)[1], method.replace("](references/", "]("))
        docs = list((master / "references").glob("*.md"))
        self.assertEqual(len(docs), 11)
        for doc in docs:
            self.assertIn(f"](references/{doc.name})", entry)
            self.assertIn(f"]({doc.name})", guide)
            self.assertNotIn("近身打斗技能", doc.read_text(encoding="utf-8"))
            self.assertEqual((director / "references" / doc.name).read_bytes(), doc.read_bytes())
        for alias in ("wally-cinematic-camera-designer", "wally-cinematic-performance-designer"):
            alias_text = self.read(alias + "/SKILL.md")
            self.assertEqual(alias_text.split("Version: ", 1)[1].split("\n\n", 1)[1], method)
            copies = REPO / alias / "references"
            self.assertEqual({p.name for p in copies.iterdir()}, {p.name for p in docs})
            for doc in docs:
                self.assertEqual((copies / doc.name).read_bytes(), doc.read_bytes())
        rules = Path("references/prompt-writing-rules.md")
        self.assertEqual((master / rules).read_bytes(), (REPO / "wally-cinematic-asset-designer" / rules).read_bytes())

    def test_sync_detects_drift_and_leaves_metadata_intact(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for skill in REPO.glob("wally-cinematic-*"):
                if skill.is_dir():
                    shutil.copytree(skill, root / skill.name)
            self.assertEqual(len(list(root.glob("*/SKILL.md"))), 9)
            script = Path("scripts/sync_video_prompt.py")
            (root / script.parent).mkdir()
            shutil.copy2(REPO / script, root / script)
            page = root / "wally-cinematic-helper/references/spoken-line.md"
            old = page.read_bytes()
            page.write_text("stale", encoding="utf-8")
            alias = root / "wally-cinematic-camera-designer/SKILL.md"
            original = alias.read_bytes()
            alias.write_bytes(original + b"obsolete")
            command = [sys.executable, "-B", str(root / script)]
            before = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(before.returncode, 0)
            self.assertIn(page.name, before.stderr)
            self.assertIn(str(alias.relative_to(root)), before.stderr)
            self.assertEqual(page.read_bytes(), b"stale")
            subprocess.run([*command, "--write"], check=True, capture_output=True)
            self.assertEqual(page.read_bytes(), old)
            self.assertEqual(alias.read_bytes(), original)
            subprocess.run(command, check=True, capture_output=True)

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
            "wally-cinematic-video-prompt",
            "wally-cinematic-sound-designer",
            "THE SHOT:",
            "VOxx",
            "Pxx-ref",
            "uniform soft studio reference light",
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
        self.assertIn("wally-cinematic-sound-designer@2026-11-29-v1.0-post-sfx-transition", skill)
        self.assertIn("wally-cinematic-video-prompt", skill)
        self.assertIn("wally-cinematic-asset-designer", skill)
        self.assertIn("VOxx", skill)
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
        self.assertIn("references/workflow-guide.md", helper)
        self.assertIn("wally-cinematic-sound-designer", workflow)
        self.assertIn("wally-cinematic-video-prompt", workflow)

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
