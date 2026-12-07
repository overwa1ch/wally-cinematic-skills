#!/usr/bin/env python3
"""Deterministic health checks for the public wally-cinematic-skills collection."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET


SKILLS = {
    "wally-cinematic-story-idea-generator": "wally-cinematic-story-idea-generator@2026-09-19-v1.2-four-act-ten-sequences",
    "wally-cinematic-helper": "wally-cinematic-helper@2026-11-29-v4.8-sound-designer",
    "wally-cinematic-screenplay-writer": "wally-cinematic-screenplay-writer@2026-10-30-v2.4-performance-camera-handoff",
    "wally-cinematic-storyboard-designer": "wally-cinematic-storyboard-designer@2026-10-24-v4.1-on-demand-tools",
    "wally-cinematic-asset-designer": "wally-cinematic-asset-designer@2026-12-03-v3.17-cxx-full-head-layout",
    "wally-cinematic-camera-designer": "wally-cinematic-camera-designer@2026-10-30-v1.5-conditional-flare",
    "wally-cinematic-performance-designer": "wally-cinematic-performance-designer@2026-10-30-v1.0-higgs-acting-fusion",
    "higgsfield-fight-scene": "higgsfield-fight-scene@2026-10-30-v2.4-project-entry",
    "wally-cinematic-visual-style-extractor": "wally-cinematic-visual-style-extractor@2026-09-14-v1.7-optional-artifacts",
    "wally-cinematic-sound-designer": "wally-cinematic-sound-designer@2026-11-29-v1.0-post-sfx-transition",
}

README_VERSIONS = {
    "wally-cinematic-story-idea-generator": "V1.2",
    "wally-cinematic-helper": "V4.8",
    "wally-cinematic-screenplay-writer": "V2.4",
    "wally-cinematic-storyboard-designer": "V4.1",
    "wally-cinematic-asset-designer": "V3.17",
    "wally-cinematic-camera-designer": "V1.5",
    "wally-cinematic-performance-designer": "V1.0",
    "higgsfield-fight-scene": "V2.4",
    "wally-cinematic-visual-style-extractor": "V1.7",
    "wally-cinematic-sound-designer": "V1.0",
}

# Byte-identical copies that let each skill work standalone.
SYNCED_COPIES = {
    "references/granularity.md": (
        "wally-cinematic-camera-designer",
        "wally-cinematic-performance-designer",
    ),
    "references/spoken-line.md": (
        "wally-cinematic-camera-designer",
        "wally-cinematic-performance-designer",
    ),
    "references/prompt-writing-rules.md": (
        "wally-cinematic-camera-designer",
        "wally-cinematic-performance-designer",
        "wally-cinematic-asset-designer",
        "higgsfield-fight-scene",
    ),
}

FROZEN_HASHES = {
    "higgsfield-fight-scene/references/source/SKILL.original.md": "411c0598aef0a6407d7a93bcff13ba35889b1233da988343a014d85a5a175a68",
    "higgsfield-fight-scene/references/source/references/jkd-core.md": "5dcd8385ed6209764038c2fd397619bed12d95fd116b8c001112ad33f839385b",
    "higgsfield-fight-scene/references/source/references/choreography-patterns.md": "691a49619c6f73263b18dbe3f79f7ed802cd8616574ee8ee26c846e47dd3c084",
    "higgsfield-fight-scene/references/source/references/moves-catalog.md": "26e9448db75fa4a60802dc3383868c86dd68a7163a7089b44c1a2a3c83bc0075",
    "higgsfield-fight-scene/references/source/references/techniques.md": "9aeb2b3520220ce5a06ba4b3af88b21b211cf055f4dc4ffcc4b84448d050afa4",
    "higgsfield-fight-scene/references/source/references/styles/wing-chun.md": "e4b9924d72a20863592ea0b81fc35c5ac9be89e2d583cf03de6c05a4988e5e56",
    "higgsfield-fight-scene/references/source/references/sources/INDEX.md": "a703fd6d608bbc0ff277cdba3dc3b2104e6793dd0f491a6c69039d2fd0c11b36",

}

IGNORED_NAMES = {".DS_Store", ".git", "__pycache__"}
RETIRED_UNIT_FRAGMENT = "".join(("s", "e", "g"))
TEXT_SUFFIXES = {
    ".body",
    ".cfg",
    ".css",
    ".csv",
    ".html",
    ".ini",
    ".js",
    ".json",
    ".jsx",
    ".md",
    ".prompt",
    ".py",
    ".sh",
    ".svg",
    ".toml",
    ".ts",
    ".tsv",
    ".tsx",
    ".txt",
    ".xml",
    ".yaml",
    ".yml",
}
TEXT_FILENAMES = {".gitignore", "LICENSE"}
MARKDOWN_LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
CODE_MD = re.compile(r"`([^`\n]+\.md(?:#[^`\n]+)?)`")

# Original upstream notes retain an INGEST filename example and a retired source.
# They are not live Wally dependencies; the wrapper disables INGEST explicitly.
ARCHIVAL_NON_DEPENDENCIES = {
    ("higgsfield-fight-scene/references/source/SKILL.original.md", "references/sources/NN-short-name.md"),
    ("higgsfield-fight-scene/references/source/references/sources/INDEX.md", "10-combat-impact-director.md"),
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def resolve_skills_root(candidate: Path) -> Path:
    for nested in (
        candidate,
        candidate / "repository",
        candidate / "live",
        candidate / "repository" / "skills",
        candidate / "skills",
    ):
        if all((nested / name).is_dir() for name in SKILLS):
            return nested
    raise FileNotFoundError(f"cannot locate all {len(SKILLS)} skill directories under {candidate}")


def iter_files(root: Path):
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in IGNORED_NAMES for part in path.parts) or path.suffix == ".pyc":
            continue
        yield path


def iter_skill_files(root: Path):
    """Yield only the managed skill trees from a collection or repo root."""
    for name in SKILLS:
        yield from iter_files(root / name)


def tree_hash(root: Path) -> str:
    lines = [f"{sha256(path)}  {path.relative_to(root).as_posix()}\n" for path in iter_files(root)]
    return hashlib.sha256("".join(lines).encode("utf-8")).hexdigest()


def parse_frontmatter(path: Path, errors: list[str]) -> tuple[str, str]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"\A---\n(?P<frontmatter>.*?)\n---\n", text, re.DOTALL)
    if not match:
        fail(errors, f"{path}: frontmatter requires exact opening and closing delimiters")
        return "", ""
    frontmatter = match.group("frontmatter")
    name_match = re.search(r"(?m)^name:\s*[\"']?([^\n\"']+)", frontmatter)
    desc_match = re.search(r"(?m)^description:\s*(\S.*)$", frontmatter)
    if not name_match or not desc_match or not desc_match.group(1).strip(" \"'"):
        fail(errors, f"{path}: frontmatter requires non-empty name and description")
        return "", ""
    return name_match.group(1).strip(), frontmatter


def strip_fenced_code_blocks(text: str) -> str:
    out: list[str] = []
    fence: str | None = None
    for line in text.splitlines():
        stripped = line.lstrip()
        if fence is None:
            if stripped.startswith("```") or stripped.startswith("~~~"):
                fence = stripped[:3]
                continue
            out.append(line)
        elif stripped.startswith(fence):
            fence = None
    return "\n".join(out)


def gfm_heading_slugs(text: str) -> set[str]:
    slugs: set[str] = set()
    counts: dict[str, int] = {}
    for line in strip_fenced_code_blocks(text).splitlines():
        match = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
        if not match:
            continue
        heading = re.sub(r"\[([^\]]*)\]\([^)]+\)", r"\1", match.group(1)).replace("`", "")
        base = "".join(
            "-" if ch == " " else ch
            for ch in heading.lower()
            if ch == " " or ch.isalnum() or ch in ("-", "_")
        )
        if not base:
            continue
        idx = counts.get(base, 0)
        counts[base] = idx + 1
        slugs.add(base if idx == 0 else f"{base}-{idx}")
    return slugs


def _validate_link_target(
    source_path: Path,
    file_part: str,
    anchor: str,
    possible: tuple[Path, ...],
    resolved_scope: Path,
    errors: list[str],
    slug_cache: dict[Path, set[str]],
) -> None:
    if not file_part and anchor:
        slugs = slug_cache.setdefault(source_path, gfm_heading_slugs(source_path.read_text(encoding="utf-8")))
        if anchor not in slugs:
            fail(errors, f"{source_path}: missing anchor #{anchor}")
        return
    valid_targets: list[Path] = []
    for target in possible:
        resolved = target.resolve()
        if (resolved == resolved_scope or resolved_scope in resolved.parents) and resolved.exists():
            valid_targets.append(resolved)
    if not valid_targets:
        fail(errors, f"{source_path}: missing reference {file_part}")
        return
    if anchor:
        md_targets = [target for target in valid_targets if target.is_file() and target.suffix == ".md"]
        if md_targets and not any(
            anchor in slug_cache.setdefault(target, gfm_heading_slugs(target.read_text(encoding="utf-8")))
            for target in md_targets
        ):
            fail(errors, f"{source_path}: missing anchor {file_part}#{anchor}")


def check_links(skills: Path, errors: list[str], *, repo_root: Path | None = None) -> None:
    slug_cache: dict[Path, set[str]] = {}
    for path in iter_skill_files(skills):
        if path.suffix != ".md":
            continue
        text = path.read_text(encoding="utf-8")
        if any(line.rstrip("\n").endswith((" ", "\t")) for line in text.splitlines(keepends=True)):
            fail(errors, f"{path}: trailing whitespace")
        candidates: list[tuple[str, bool]] = [(m.group(1), False) for m in MARKDOWN_LINK.finditer(text)]
        candidates.extend((m.group(1), True) for m in CODE_MD.finditer(text))
        relative = path.relative_to(skills)
        owner = skills / relative.parts[0] if relative.parts[0] in SKILLS else skills
        resolved_owner = owner.resolve()
        for raw, is_code_md in candidates:
            raw_stripped = raw.strip()
            if raw_stripped.startswith(("http://", "https://", "mailto:", "/")):
                continue
            if "#" in raw_stripped:
                file_part, anchor = (part.strip() for part in raw_stripped.split("#", 1))
            else:
                file_part, anchor = raw_stripped, ""
            if (relative.as_posix(), file_part) in ARCHIVAL_NON_DEPENDENCIES:
                continue
            if any(token in file_part for token in ("<", ">", "*", "[", "]")):
                continue
            if is_code_md and " " in file_part:
                continue
            if not file_part and not anchor:
                continue
            possible = (
                path.parent / file_part,
                owner / file_part,
                owner / "references" / file_part,
                owner / "templates" / file_part,
                owner / "types" / file_part,
            )
            _validate_link_target(path, file_part, anchor, possible, resolved_owner, errors, slug_cache)

    if repo_root is not None:
        resolved_repo = repo_root.resolve()
        for doc_name in ("README.md", "THIRD_PARTY_NOTICES.md", "CHANGELOG.md"):
            doc_path = repo_root / doc_name
            if not doc_path.is_file():
                continue
            text = doc_path.read_text(encoding="utf-8")
            if any(line.rstrip("\n").endswith((" ", "\t")) for line in text.splitlines(keepends=True)):
                fail(errors, f"{doc_path}: trailing whitespace")
            for match in MARKDOWN_LINK.finditer(text):
                raw_stripped = match.group(1).strip()
                if raw_stripped.startswith(("http://", "https://", "mailto:", "/")):
                    continue
                if "#" in raw_stripped:
                    file_part, anchor = (part.strip() for part in raw_stripped.split("#", 1))
                else:
                    file_part, anchor = raw_stripped, ""
                if any(token in file_part for token in ("<", ">", "*", "[", "]")):
                    continue
                if not file_part and not anchor:
                    continue
                possible = (doc_path.parent / file_part, repo_root / file_part)
                _validate_link_target(doc_path, file_part, anchor, possible, resolved_repo, errors, slug_cache)


def check_public_safety(root: Path, errors: list[str], *, skills_only: bool = False) -> None:
    # Build these tokens from harmless pieces so the validator can scan its own
    # source without treating the policy definitions as leaked content.
    forbidden = (
        "/" + "Users" + "/",
        "/" + "Applications" + "/",
        "BEGIN " + "OPENSSH PRIVATE KEY",
        "BEGIN " + "PRIVATE KEY",
        ".codex/" + "sessions/",
        "build-perfect-" + "ai-video-skill",
        "dreamina-" + "canvas-cli",
        "libtv-" + "cli",
        "Skill " + "Library",
        "skill-" + "library",
        "skill_" + "root",
        "`" + "sound" + "`",
        "feishu-doc-" + "multimodal-fetch",
        "knowledge-" + "broll",
        "wally-action-" + "designer-6f",
        "wally-cinematic-action-" + "designer-6f",
    )
    forbidden_patterns = (
        re.compile(r"(?<!wally-)(?<!wally-cinematic-)" + "sound" + r"-design\b"),
        re.compile(r"\bload_" + r"[0-9a-f]{32}\b"),
        re.compile(r"即梦\s*" + "director", re.IGNORECASE),
        re.compile(
            r"wally-(?:cinematic-)?" + r"helper.{0,40}v5\.0|v5\.0.{0,40}wally-(?:cinematic-)?" + "helper",
            re.IGNORECASE,
        ),
    )
    files = list(iter_skill_files(root) if skills_only else iter_files(root))
    for path in files:
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in TEXT_FILENAMES:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for token in forbidden:
            if token in text:
                fail(errors, f"{path}: public-safety token {token!r}")
        for pattern in forbidden_patterns:
            if pattern.search(text):
                fail(errors, f"{path}: public-safety pattern {pattern.pattern!r}")
    skills_base = root if skills_only else (resolve_skills_root(root) if all((root / name).is_dir() for name in SKILLS) else root)
    skill_only_tokens = (
        "wally-" + "action-designer",
        "wally-cinematic-" + "action-designer",
    )
    for path in iter_skill_files(skills_base):
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in TEXT_FILENAMES:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for skill_only_token in skill_only_tokens:
            if skill_only_token in text:
                fail(errors, f"{path}: non-public split reference {skill_only_token!r}")


def check_retired_unit_absent(
    root: Path, errors: list[str], *, skills_only: bool = False
) -> None:
    """Prevent the removed intermediate story-unit vocabulary from returning."""
    files = iter_skill_files(root) if skills_only else iter_files(root)
    for path in files:
        relative = path.relative_to(root).as_posix()
        if RETIRED_UNIT_FRAGMENT in relative.casefold():
            fail(errors, f"retired story-unit token remains in path: {relative}")
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in TEXT_FILENAMES:
            continue
        # Frozen third-party video notes use unrelated source-timing vocabulary.
        # Keep their original bytes; public-safety and source hashes still apply.
        if relative.startswith("higgsfield-fight-scene/references/source/"):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if RETIRED_UNIT_FRAGMENT in text.casefold():
            fail(errors, f"retired story-unit token remains in file: {relative}")


def check_frozen(skills: Path, errors: list[str]) -> None:
    for relative, expected in FROZEN_HASHES.items():
        path = skills / relative
        if not path.is_file():
            fail(errors, f"missing frozen surface {relative}")
        elif sha256(path) != expected:
            fail(errors, f"frozen surface changed: {relative}")
    manifest_path = skills / "higgsfield-fight-scene/source-manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        expected = manifest["source_files_sha256"]
    except (OSError, ValueError, KeyError) as exc:
        fail(errors, f"Fight source manifest is missing or invalid: {exc}")
        return
    source_root = skills / "higgsfield-fight-scene/references/source"
    actual = {path.relative_to(source_root).as_posix(): sha256(path)
              for path in iter_files(source_root)}
    if len(expected) != 56 or actual != expected:
        fail(errors, "Fight source inventory or original bytes differ from the 56-file manifest")


def check_module_contracts(skills: Path, errors: list[str]) -> None:
    helper = (skills / "wally-cinematic-helper/SKILL.md").read_text(encoding="utf-8")
    helper_workflow = (skills / "wally-cinematic-helper/references/workflow-guide.md").read_text(encoding="utf-8")
    if "hand those revisions to `wally-cinematic-storyboard-designer` for integration" not in helper_workflow:
        fail(errors, "Helper does not hand whitebox-exposed shot revisions to Storyboard Designer")
    if "When the updated director script returns" not in helper_workflow:
        fail(errors, "Helper can approve before the specialist returns an updated director script")
    if "Do not author or revise any specialist product." not in helper:
        fail(errors, "Helper specialist-product boundary is missing")
    if "integrate every named shot-design revision" in helper_workflow:
        fail(errors, "Helper still claims specialist shot-design revision work")
    screenplay_root = skills / "wally-cinematic-screenplay-writer"
    screenplay = (screenplay_root / "SKILL.md").read_text(encoding="utf-8")
    development_path = screenplay_root / "references/development-workflow.md"
    if "references/development-workflow.md" not in screenplay or not development_path.is_file():
        fail(errors, "Screenplay conditional development reference is not discoverable")
    else:
        screenplay += "\n" + development_path.read_text(encoding="utf-8")
    screenplay_frontmatter = re.match(r"\A---\n(.*?)\n---\n", screenplay, re.DOTALL)
    frontmatter_text = screenplay_frontmatter.group(1) if screenplay_frontmatter else ""
    for trigger in ("原创对白", "台词写作", "对白改写", "对白诊断"):
        if trigger not in frontmatter_text:
            fail(errors, f"Screenplay frontmatter is missing dialogue trigger {trigger}")

    four_format_patterns = {
        "1-3 minute concept ultrashort": (
            r"(?:概念超短片.{0,40}1\s*[-–]\s*3\s*分钟|"
            r"1\s*[-–]\s*3\s*分钟.{0,40}概念超短片)"
        ),
        "5-10 minute narrative short": (
            r"(?:叙事短片.{0,40}5\s*[-–]\s*10\s*分钟|"
            r"5\s*[-–]\s*10\s*分钟.{0,40}叙事短片)"
        ),
        "feature": r"(?:长片.{0,20}90(?:\s*[-–]\s*100)?\s*分钟|90(?:\s*[-–]\s*100)?\s*分钟.{0,20}长片)",
        "series": r"(?:剧集.{0,40}(?:连续剧|多集内容)|多集剧集)",
    }
    if not any(label in screenplay for label in ("四格式", "四种格式")):
        fail(errors, "Screenplay does not declare the four-format contract")
    for label, pattern in four_format_patterns.items():
        if not re.search(pattern, screenplay, re.DOTALL):
            fail(errors, f"Screenplay four-format route is missing: {label}")
    for phrase in (
        "四种格式是创作方法路由",
        "实际体量偏离默认值",
        "已有材料的定向对白",
    ):
        if phrase not in screenplay:
            fail(errors, f"Screenplay four-format scaling or scoped-task rule is missing: {phrase}")

    screenplay_markdown = [
        path.read_text(encoding="utf-8")
        for path in iter_files(screenplay_root)
        if path.suffix == ".md"
    ]
    all_screenplay = "\n".join(screenplay_markdown)
    if "叙事超短片" in all_screenplay:
        fail(errors, "Screenplay active tree retains the retired narrative-ultrashort route")

    workflow_match = re.search(
        r"(?ms)^#{2,3} (?:(?:叙事类)?通用八步流程|Workflow)\s*\n(?P<body>.*?)(?=^#{2,3} |^---\s*$|\Z)",
        screenplay,
    )
    expected_workflow = (
        "破题与核心动作",
        "梗概草稿",
        "人物深度与弧光",
        "前史与世界观",
        "结构大纲",
        "场景拆解",
        "场景写作",
        "剧本医生",
    )
    workflow_names: tuple[str, ...] = ()
    if workflow_match:
        parsed_names: list[str] = []
        for raw_name in re.findall(r"(?m)^[1-8]\.\s+(.+)$", workflow_match.group("body")):
            bold_name = re.match(r"\*\*(.+?)\*\*", raw_name)
            parsed_names.append(
                bold_name.group(1) if bold_name else raw_name.split(" —", 1)[0].strip()
            )
        workflow_names = tuple(parsed_names)
    if workflow_names != expected_workflow:
        fail(errors, "Screenplay narrative eight-step source of truth is missing or reordered")
    for phrase in (
        "### 八步基础交付合同",
        "目标 → 阻碍 → 结果或失败代价",
        "用户要求改写时同时给可直接替换的改写稿",
    ):
        if phrase not in screenplay:
            fail(errors, f"Screenplay narrative base deliverable contract is missing: {phrase}")

    concept_format = (screenplay_root / "references/format-ultrashort.md").read_text(encoding="utf-8")
    concept_workflow = concept_format.split("## What-If工作流", 1)[-1].split("## Part B", 1)[0]
    concept_steps = tuple(
        re.findall(r"(?m)^### What-If 第[一二三]步：(.+)$", concept_workflow)
    )
    if concept_steps != ("概念锻造", "结构与视听设计", "全片剧本"):
        fail(errors, "Screenplay concept-ultrashort three-step workflow is missing or reordered")
    how_to_workflow = concept_format.split("## How-to-Tell工作流", 1)[-1].split("## Part C", 1)[0]
    how_to_steps = tuple(
        re.findall(r"(?m)^### How-to-Tell 第[一二三]步：(.+)$", how_to_workflow)
    )
    if how_to_steps != ("形式发现", "结构与视听设计", "全片剧本"):
        fail(errors, "Screenplay How-to-Tell three-step workflow is missing or reordered")
    for phrase in (
        "不套用 What-If 的 A–E 结构",
        "不强制设 What-If 式翻转",
    ):
        if phrase not in how_to_workflow:
            fail(errors, f"Screenplay How-to-Tell retains a What-If conflict: {phrase}")
    if "所有“3分钟”与“1-3分钟”检查均改用作品定义中的真实目标时长" not in concept_format:
        fail(errors, "Screenplay concept route declares scaling but its reference retains hard duration checks")
    if not re.search(r"概念超短片.{0,100}三步|三步.{0,100}概念超短片", screenplay, re.DOTALL):
        fail(errors, "Screenplay entry does not declare the concept-ultrashort three-step exception")

    intermediate_menu = "\n".join(
        (
            "[通过]：接受当前交付并继续",
            "[修改]：留在当前步骤修改",
            "[自检]：查看当前步骤检查结果",
        )
    )
    final_menu = "\n".join(
        (
            "[通过并锁定]：完成并锁定当前交付范围",
            "[修改]：继续精修当前交付范围",
            "[自检]：查看当前步骤检查结果",
        )
    )
    if screenplay.count(intermediate_menu) != 1:
        fail(errors, "Screenplay must define the exact intermediate approval menu once")
    if screenplay.count(final_menu) != 1:
        fail(errors, "Screenplay must define the exact final approval menu once")

    stale_phrases = (
        "结构大纲（第三步）", "剧本写作（第五步）", "场景拆解（第四步）",
        "短片第二步（人物深度）", "长片第四步（场景拆解）",
        "长片第三步（结构大纲）", "逐集进入六步工作流",
        "完整六步工作流", "[通过]：进入下一步",
        "[通过并锁定]：完成并锁定当前剧本",
    )
    for phrase in stale_phrases:
        if phrase in all_screenplay:
            fail(errors, f"Screenplay stale workflow phrase: {phrase}")
    screenplay_references = "\n".join(
        path.read_text(encoding="utf-8")
        for path in iter_files(screenplay_root / "references")
        if path.suffix == ".md" and path.name != "development-workflow.md"
    )
    for phrase in (
        "请选择：回复",
        '请回复"通过"',
        "请回复“通过”",
        "进入[自检环节]",
        "[通过并锁定]",
    ):
        if phrase in screenplay_references:
            fail(errors, f"Screenplay format reference retains a local approval-menu variant: {phrase}")

    short_format = (screenplay_root / "references/format-short.md").read_text(encoding="utf-8")
    short_steps = tuple(
        re.findall(r"(?m)^### 第[一二三四五六七八]步：(.+)$", short_format)
    )
    if short_steps != expected_workflow:
        fail(errors, "Screenplay short-format headings do not match the narrative eight-step source")
    if not all(
        phrase in short_format
        for phrase in (
            "用户要求改写时",
            "可直接替换的改写稿",
            "不回滚范围外已通过的决定",
            "定向任务只检本轮范围及必要上下文",
            "该步未全部完成时",
        )
    ):
        fail(errors, "Screenplay doctor does not deliver scoped, directly usable rewrites")
    if "按作品定义中的真实目标时长等比调整" not in short_format:
        fail(errors, "Screenplay short route declares scaling but its reference lacks the scale rule")

    series_format = (screenplay_root / "references/format-series.md").read_text(encoding="utf-8")
    for heading in (
        "## 阶段 A：季度规划",
        "## 阶段 B：分集大纲",
        "## 阶段 C：逐集剧本（通用八步流程）",
    ):
        if heading not in series_format:
            fail(errors, f"Screenplay series workflow is missing: {heading}")
    if "配置不是独立审批阶段" not in series_format:
        fail(errors, "Screenplay series configuration creates an ambiguous extra gate")
    feature_format = (screenplay_root / "references/format-feature.md").read_text(encoding="utf-8")
    if "format-short.md" in feature_format:
        fail(errors, "Screenplay feature workflow has an implicit short-format dependency")
    if "逐集进入 [开发细则](development-workflow.md) 的八步基础交付合同，并叠加以下剧集单集要求" not in series_format:
        fail(errors, "Screenplay series episode workflow does not inherit the base deliverables")
    for phrase in (
        "引用并确认阶段 B 中本集 Logline 与结构概要",
        "引用并确认阶段 A 前史",
        "步骤 2 与步骤 4 默认直接引用并确认阶段 B／阶段 A 既有产物",
        "定向任务只检本轮范围与必要连续性",
        "分步开发中每约 6 场可为一交付批次",
    ):
        if phrase not in series_format:
            fail(errors, f"Screenplay series overlay conflict remains: {phrase}")
    for phrase in (
        "定向对白、旁白、场景或结构任务只执行本轮范围及必要上下文中的适用项",
        "全部通过后再进第八步",
    ):
        if phrase not in feature_format:
            fail(errors, f"Screenplay feature overlay conflict remains: {phrase}")

    if "已有材料" not in screenplay or not any(
        phrase in screenplay for phrase in ("最新可用", "当前可用", "匹配步骤", "当前阶段")
    ):
        fail(errors, "Screenplay does not resume supplied material from its current usable stage")
    for phrase in (
        "自检只覆盖当前步骤、用户本轮范围及其必要上下文",
        "该步尚未完成时",
        "锁定只作用于本轮明确交付的范围",
        "无需完整格式路由的独立定向对白",
    ):
        if phrase not in screenplay:
            fail(errors, f"Screenplay scoped continuation contract is missing: {phrase}")
    if "并非内容审批或锁定" not in (
        screenplay_root / "references/memory-checkpoints.md"
    ).read_text(encoding="utf-8"):
        fail(errors, "Screenplay memory checkpoint is ambiguous with approval locking")

    work_definition_fields = (
        "作品形态：",
        "目标体量：",
        "题材类型：",
        "商业属性 / 内容功能：",
        "叙事方式：",
        "视听定位：",
    )
    if "## 作品定义" not in screenplay:
        fail(errors, "Screenplay work-definition block is missing")
    for field in work_definition_fields:
        if field not in screenplay:
            fail(errors, f"Screenplay work-definition field is missing: {field}")
    if "题材类别自动当成视听定位" not in screenplay:
        fail(errors, "Screenplay work definition permits unsupported visual-style inference")

    if not all(
        token in screenplay
        for token in ("wally-cinematic-performance-designer", "wally-cinematic-camera-designer", "已批准")
    ):
        fail(errors, "Screenplay dialogue ownership boundary with Performance and Camera is missing")

    clarification_contexts = [
        screenplay[max(0, match.start() - 100):match.end() + 320]
        for match in re.finditer("完整叙事", screenplay)
    ]
    if not any(
        re.search(r"1\s*[-–]\s*3\s*分钟", context)
        and re.search(r"3\s*[-–]\s*5\s*分钟", context)
        and "概念超短片" in context
        and re.search(r"5\s*[-–]\s*10\s*分钟", context)
        and any(word in context for word in ("确认", "澄清", "选择", "询问", "问"))
        for context in clarification_contexts
    ):
        fail(errors, "Screenplay lacks the 1-3 / 3-5 minute narrative clarification rule")

    # Prose health is reviewed semantically. Retired output templates must not
    # be kept alive by checks for their exact field or timecode sentences.
    camera_root = skills / "wally-cinematic-camera-designer"
    camera_entry = (camera_root / "SKILL.md").read_text(encoding="utf-8")
    for reference in (
        "contract.md", "camera-craft.md", "optics-anamorphic.md",
        "camera-troubleshooting.md", "review.md", "granularity.md",
        "spoken-line.md", "prompt-writing-rules.md",
    ):
        if f"references/{reference}" not in camera_entry:
            fail(errors, f"Camera task reference is not discoverable: {reference}")
    camera_contract = (camera_root / "references/contract.md").read_text(encoding="utf-8")
    sections = re.search(r"## 段落与顺序.*?```text\n(.*?)```", camera_contract, re.DOTALL)
    expected_sections = (
        "REFERENCE:", "FORMAT:", "STYLE:", "CAMERA:", "ACTING TASKS:",
        "THE SHOT:", "SPOKEN LINE:", "LIGHT:", "AUDIO:", "NEGATIVE:",
    )
    if not sections or tuple(sections.group(1).split()) != tuple(
        word for label in expected_sections for word in label.split()
    ):
        fail(errors, "Camera contract must declare the ten prompt sections in order")
    for phrase in (
        "白模视频只参考大致运镜、人物调度和分镜构图",
        "逐拍表演只在 THE SHOT 出现一次",
        "### 组装检查",
        "分镜已给出的机位、景别与朝向写进对应 SHOT",
        "**地点空间：**",
        "绑定场景参考时",
        "默认使用 2.39:1 变形宽银幕胶片观感",
        "默认只用于没有方向的时候",
        "画面里有明亮的实际光源时",
    ):
        if phrase not in camera_contract:
            fail(errors, f"Camera contract is missing: {phrase}")

    for phrase in (
        "wally-cinematic-storyboard-designer",
        "wally-cinematic-sound-designer",
        "作品定义",
    ):
        if phrase not in camera_entry:
            fail(errors, f"Camera entry is missing 3-split boundary: {phrase}")
    camera_troubleshooting = (camera_root / "references/camera-troubleshooting.md").read_text(encoding="utf-8")
    if "对应视角素材" in camera_troubleshooting:
        fail(errors, "Camera troubleshooting retains retired multi-angle phrase")
    for forbidden_style in ("MEGA-REAL", "NOBODY can tell", "不写汗液、汗湿描写"):
        if forbidden_style in camera_contract:
            fail(errors, f"Camera contract retains deprecated phrase: {forbidden_style}")
    camera_granularity = (camera_root / "references/granularity.md").read_text(encoding="utf-8")
    if "仅在剧情或用户明确要求时写入" not in camera_granularity:
        fail(errors, "Camera granularity lacks conditional sweat-detail wording")

    performance_root = skills / "wally-cinematic-performance-designer"
    performance_entry = (performance_root / "SKILL.md").read_text(encoding="utf-8")
    for reference in (
        "acting-method.md", "performance-fields.md", "granularity.md",
        "interaction-examples.md", "spoken-line.md", "prompt-writing-rules.md",
    ):
        if f"references/{reference}" not in performance_entry:
            fail(errors, f"Performance task reference is not discoverable: {reference}")
    if "完整档先交付设计说明" not in performance_entry:
        fail(errors, "Performance entry lacks the full-tier design-note confirmation")
    if "作品定义" not in performance_entry:
        fail(errors, "Performance entry is missing ## 作品定义 inheritance")
    performance_fields = (performance_root / "references/performance-fields.md").read_text(encoding="utf-8")
    if "逐拍表演只出现在 THE SHOT 的时间段里" not in performance_fields:
        fail(errors, "Performance delivery repeats beats outside THE SHOT")

    sound_root = skills / "wally-cinematic-sound-designer"
    sound_entry = (sound_root / "SKILL.md").read_text(encoding="utf-8")
    for token in ("references/cues.md", "references/examples.md", "references/music-transition.md", "wally-cinematic-camera-designer"):
        if token not in sound_entry:
            fail(errors, f"Sound designer entry is missing: {token}")
    sound_transition = (sound_root / "references/music-transition.md").read_text(encoding="utf-8")
    for token in ("../scripts/render_transition.py", "../assets/music-transition/SOURCES.md"):
        if token not in sound_transition:
            fail(errors, f"Sound music-transition doc is missing: {token}")
    if not (sound_root / "scripts/render_transition.py").is_file():
        fail(errors, "Sound designer render_transition.py is missing")
    for sound_asset in (
        "01_Riser.flac",
        "02_Gate_Hit.flac",
        "03_Short_Tail.flac",
        "04_Windy_Swish.flac",
        "05_Wind_Chimes.flac",
        "SOURCES.md",
    ):
        if not (sound_root / "assets/music-transition" / sound_asset).is_file():
            fail(errors, f"Sound designer asset is missing: {sound_asset}")

    fight_root = skills / "higgsfield-fight-scene"
    fight_entry_path = fight_root / "SKILL.md"
    if not fight_entry_path.is_file():
        fail(errors, "higgsfield-fight-scene project entry is missing")
    else:
        fight_name, fight_frontmatter = parse_frontmatter(fight_entry_path, errors)
        if fight_name != "higgsfield-fight-scene" or "Use only when explicitly requested" not in fight_frontmatter:
            fail(errors, "higgsfield-fight-scene must be an explicit-only entry")
        fight_policy = (fight_root / "agents/openai.yaml").read_text(encoding="utf-8")
        if "allow_implicit_invocation: false" not in fight_policy:
            fail(errors, "higgsfield-fight-scene must disable implicit invocation")
    for retired in (
        "story-idea-generator",
        "wally-helper",
        "wally-screenplay-writer",
        "wally-storyboard-designer",
        "wally-asset-designer",
        "wally-camera-designer",
        "wally-performance-designer",
        "wally-visual-style-extractor",
        "wally-sound-designer",
        "wally-action-designer",
        "wally-cinematic-action-designer",
        "wally-action-designer-v329",
        "wally-action-designer-v354",
        "anerneq-action-designer",
    ):
        if (skills / retired).exists():
            fail(errors, f"Retired skill directory remains active: {retired}")

    for relative, owners in SYNCED_COPIES.items():
        digests = {}
        for owner in owners:
            path = skills / owner / relative
            if not path.is_file():
                fail(errors, f"Synced copy is missing: {owner}/{relative}")
            else:
                digests[owner] = sha256(path)
        if len(set(digests.values())) > 1:
            fail(errors, f"Synced copies differ for {relative}: {sorted(digests)}")

    storyboard_root = skills / "wally-cinematic-storyboard-designer"
    storyboard = (storyboard_root / "SKILL.md").read_text(encoding="utf-8")
    storyboard_tree = "\n".join(path.read_text(encoding="utf-8") for path in iter_files(storyboard_root) if path.suffix == ".md")
    if "handoff-to-storyboard.md" in storyboard_tree:
        fail(errors, "Storyboard retains dead handoff reference")
    if "READY_FOR_FIXED_STORYBOARD_PROMPT" in storyboard_tree:
        fail(errors, "Storyboard retains obsolete READY gate")
    for token in ("分场剧本", "表格", "图片", "局部产物", "冲突草稿", "混合材料"):
        if token not in storyboard:
            fail(errors, f"Storyboard open-input contract is missing {token!r}")
    svg_rules = (storyboard_root / "references/scene-layout-svg-rules.md").read_text(encoding="utf-8")
    for phrase in (
        "严格使用显式源场景。",
        "只呈现初始状态。",
        "仅包含有效交互元素与必要空间锚点。",
        "保持真实俯视几何与朝向。",
        "仅列出缺项并停止",
    ):
        if phrase not in svg_rules:
            fail(errors, f"Storyboard Scene SVG route is missing: {phrase}")
    if re.search(r"(?i)full[- ]chain|WAITING_FOR_|## Output gates", storyboard_tree):
        fail(errors, "Storyboard retains a cross-module lifecycle or approval gate")
    if "测试层" in storyboard_tree:
        fail(errors, "Storyboard reverted to retired V4.0 test-layer framing")
    for phrase in (
        "分镜脚本、白模视频、场景布局与提示词检查可分别取用",
        "保留最新明确或已批准的 `作品定义`",
    ):
        if phrase not in storyboard:
            fail(errors, f"Storyboard work-definition inheritance is missing: {phrase}")
    director_contract = (storyboard_root / "references/director-script-output-contract.md").read_text(encoding="utf-8")
    for phrase in (
        "当源剧本包含 `## 作品定义` 区块时，将其逐字复制到完整分镜脚本中",
        "## 作品定义",
        "## 定向修订",
        "## 镜头格式",
        "## 画面内容合同",
        "默认只写一个主要主体和一个核心可见动作或状态",
        "前景、背景和道具都不是必填项",
    ):
        if phrase not in director_contract:
            fail(errors, f"Storyboard director-script contract is missing: {phrase}")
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
        if (storyboard_root / retired).exists():
            fail(errors, f"Storyboard retains retired guide {retired}")
    for phrase in ("visual-optimization-rules.md", "storyboard-design.md", "storyboard-review.md", "main-shot-adjudication.md", "continuity-validation-rules.md", "ai-video-composition-rules.md", "storyboard-style-contract.md"):
        if phrase in storyboard_tree:
            fail(errors, f"Storyboard still references retired guide {phrase}")
    for retired in (
        "references/preview.md",
        "templates/preview-prompt.md",
        "examples/preview-documentary.md",
        "types/multi-angle.md",
        "types/multi-angle-2x2.md",
    ):
        if (skills / "wally-cinematic-asset-designer" / retired).exists():
            fail(errors, f"Asset retains retired resource {retired}")

    asset_root = skills / "wally-cinematic-asset-designer"
    for board in ("assets/cxx-layout-board.png", "assets/pxx-layout-board.png"):
        board_path = asset_root / board
        if not board_path.is_file() or board_path.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
            fail(errors, f"Asset V3.17 PNG layout board missing or invalid: {board}")
    for rel in (
        "types/cxx.md",
        "types/dynamic-character-video.md",
        "templates/dynamic-character-reference-10s.txt",
        "assets/cxx-layout-board.svg",
    ):
        rel_text = (asset_root / rel).read_text(encoding="utf-8")
        for retired_phrase in ("颈部水平裁切", "颈部裁切", "无头正面", "左栏露头", "左栏露出头部"):
            if retired_phrase in rel_text:
                fail(errors, f"Asset V3.17 retains retired headless phrase {retired_phrase!r} in {rel}")
    if (asset_root / "templates/dynamic-character-reference-10s 2.txt").exists():
        fail(errors, "Asset retains duplicate dynamic-character-reference-10s 2.txt")

    prop_state = asset_root / "types/pxx-state.md"
    if not prop_state.is_file():
        fail(errors, "Static Pxx-state contract is missing")
    else:
        state_text = prop_state.read_text(encoding="utf-8")
        labels = (
            "**参考绑定**", "**目标状态**", "**状态变化**",
            "**保持不变**", "**材质与物理表现**",
        )
        positions = [state_text.find(label) for label in labels]
        if any(position < 0 for position in positions) or positions != sorted(positions):
            fail(errors, "Static Pxx-state core fields are missing or out of order")
        for phrase in (
            "一个已批准基础 `Pxx`", "缺图时指出缺失并停止",
            "仅在用户明确要求草案", "画面只呈现一个目标状态",
            "每个目标状态单做一张主视图",
        ):
            if phrase not in state_text:
                fail(errors, f"Static Pxx-state contract is missing: {phrase}")

    visual_skill = (skills / "wally-cinematic-visual-style-extractor/SKILL.md").read_text(encoding="utf-8")
    visual_templates = (skills / "wally-cinematic-visual-style-extractor/references/style-extraction-templates.md").read_text(encoding="utf-8")
    if "## Boundaries" not in visual_skill:
        fail(errors, "Visual Style boundaries section is missing")
    for phrase in (
        "static assets",
        "shot sequences",
        "dialogue, audio",
        "final image/video prompts",
    ):
        if phrase not in visual_skill:
            fail(errors, f"Visual Style boundary is missing: {phrase}")
    if (
        "keeps `subject`, `scene`, and `camera` strictly user-supplied or fillable placeholders" not in visual_skill
        or "never in `camera`" not in visual_templates
    ):
        fail(errors, "Visual Style does not protect subject/scene/camera JSON ownership")
    for forbidden_ref in (
        "wally-action-designer",
        "wally-cinematic-action-designer",
        "HYPER-REAL CAPTURE",
        "Director-General Hub",
    ):
        if forbidden_ref in visual_skill:
            fail(errors, f"Visual Style retains non-public reference: {forbidden_ref}")
    analysis_section = visual_templates.split("## Analysis Card", 1)[-1].split("## Three-Stage Brief", 1)[0]
    analysis_blocks = re.findall(r"```text\n(.*?)```", analysis_section, re.DOTALL)
    if not analysis_blocks or len(re.findall(r"(?m)^Evidence strength:\s*$", analysis_blocks[0])) != 1:
        fail(errors, "Analysis Card must have exactly one top-level Evidence strength owner")
    for phrase in (
        "Canonical match: none confirmed",
        "direct source URL or precise offline source note",
        "its direct relevance, and match strength",
        '"term": "<canonical or supporting established term>"',
        '"camera": "<user-supplied camera value, or reusable placeholder>"',
    ):
        if phrase not in visual_templates and phrase not in visual_skill:
            fail(errors, f"Visual Style evidence/JSON contract is missing: {phrase}")
    if "repeated style tendency" in visual_templates:
        fail(errors, "Visual Style JSON camera still permits inferred style tendency")


def check_machine_files(skills: Path, errors: list[str]) -> None:
    for path in iter_skill_files(skills):
        try:
            if path.suffix == ".json":
                json.loads(path.read_text(encoding="utf-8"))
            elif path.suffix == ".svg":
                ET.parse(path)
            elif path.suffix == ".py":
                compile(path.read_text(encoding="utf-8"), str(path), "exec")
        except Exception as exc:  # noqa: BLE001 - aggregate all deterministic failures
            fail(errors, f"{path}: {exc}")


def check_repository_metadata(root: Path, errors: list[str]) -> None:
    """Check public-repository declarations when the supplied root is a repo."""
    readme_path = root / "README.md"
    changelog_path = root / "CHANGELOG.md"
    workflow_path = root / ".github/workflows/validate-wally-cinematic-skills.yml"
    test_path = root / "tests/test_wally_cinematic_contracts.py"
    if not readme_path.is_file():
        return

    readme = readme_path.read_text(encoding="utf-8")
    changelog = changelog_path.read_text(encoding="utf-8") if changelog_path.is_file() else ""
    for name, version in README_VERSIONS.items():
        if f"| `{name}` | {version} |" not in readme:
            fail(errors, f"README version table is inconsistent for {name} {version}")
    if "六项 skill 完成协调健康修复" not in changelog:
        fail(errors, "CHANGELOG lacks the coordinated 2026-07-22 release entry")
    if "Helper V3.11、Screenplay V1.7 与 Storyboard V1.19" not in changelog:
        fail(errors, "CHANGELOG lacks the coordinated 2026-07-28 contract repair entry")
    if "Helper 升级为 V3.12" not in changelog or ".agents/skills" not in changelog:
        fail(errors, "CHANGELOG lacks the 2026-08-03 Wally project-scope cutover entry")
    if "Helper 升级为 V4.0" not in changelog or "Storyboard 升级为 V2.1" not in changelog:
        fail(errors, "CHANGELOG lacks the 2026-08-18 source-scene migration entry")
    if "Storyboard 升级为 V3.9" not in changelog or "四条规则" not in changelog:
        fail(errors, "CHANGELOG lacks the 2026-08-19 Storyboard V3.9 four-rule layout entry")
    if "Screenplay 升级为 V2.0" not in changelog or "正式收敛为四种格式" not in changelog:
        fail(errors, "CHANGELOG lacks the 2026-08-18 Screenplay V2.0 entry")
    notices_path = root / "THIRD_PARTY_NOTICES.md"
    if not notices_path.is_file() or "wally-cinematic-sound-designer/assets/music-transition/SOURCES.md" not in notices_path.read_text(encoding="utf-8"):
        fail(errors, "THIRD_PARTY_NOTICES.md lacks wally-cinematic-sound-designer CC0 attribution reference")
    if not workflow_path.is_file() or "validate-wally-cinematic-skills:" not in workflow_path.read_text(encoding="utf-8"):
        fail(errors, "validate-wally-cinematic-skills GitHub Actions job is missing")
    if not test_path.is_file():
        fail(errors, "anonymous contract unittest module is missing")


def compare_trees(left: Path, right: Path, label: str, errors: list[str]) -> None:
    for name in SKILLS:
        a = tree_hash(left / name)
        b = tree_hash(right / name)
        if a != b:
            fail(errors, f"{label}: {name} tree mismatch ({a} != {b})")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skills-root", type=Path, required=True)
    parser.add_argument("--repo-root", type=Path)
    parser.add_argument("--snapshot-root", type=Path)
    args = parser.parse_args()

    errors: list[str] = []
    supplied_root = args.skills_root.resolve()
    skills = resolve_skills_root(supplied_root)

    for directory, version in SKILLS.items():
        root = skills / directory
        skill_file = root / "SKILL.md"
        if not skill_file.is_file():
            fail(errors, f"{directory}: missing SKILL.md")
            continue
        name, _frontmatter = parse_frontmatter(skill_file, errors)
        if name != directory:
            fail(errors, f"{directory}: frontmatter name is {name!r}")
        if version not in skill_file.read_text(encoding="utf-8"):
            fail(errors, f"{directory}: target version {version} not found")
        policy = root / "agents/openai.yaml"
        if not policy.is_file() or not re.search(
            r"(?m)^\s+allow_implicit_invocation:\s*false\s*$",
            policy.read_text(encoding="utf-8") if policy.is_file() else "",
        ):
            fail(errors, f"{directory}: shared entry must disable implicit invocation")

    check_links(
        skills,
        errors,
        repo_root=supplied_root if (supplied_root / "README.md").is_file() else None,
    )
    if (supplied_root / "README.md").is_file():
        check_retired_unit_absent(supplied_root, errors)
    else:
        check_retired_unit_absent(skills, errors, skills_only=True)
    check_frozen(skills, errors)
    check_module_contracts(skills, errors)
    check_machine_files(skills, errors)
    check_repository_metadata(supplied_root, errors)

    if args.repo_root:
        compare_trees(skills, resolve_skills_root(args.repo_root.resolve()), "repository", errors)
    if args.snapshot_root:
        compare_trees(skills, resolve_skills_root(args.snapshot_root.resolve()), "snapshot", errors)

    if args.repo_root:
        check_public_safety(args.repo_root.resolve(), errors)
    elif (supplied_root / "README.md").is_file():
        check_public_safety(supplied_root, errors)
    else:
        check_public_safety(skills, errors, skills_only=True)

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"FAIL: {len(errors)} issue(s)", file=sys.stderr)
        return 1

    print(f"PASS: {len(SKILLS)} wally-cinematic-skills healthy at {skills}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
