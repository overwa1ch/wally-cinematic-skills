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

if __package__:
    from .sync_video_prompt import ALIASES, HELPER, REFERENCES, VIDEO, check_copies
else:
    from sync_video_prompt import ALIASES, HELPER, REFERENCES, VIDEO, check_copies


SKILLS = {
    VIDEO: "wally-cinematic-video-prompt@2026-12-21-v1.0-unified-prompt",
    "wally-cinematic-story-idea-generator": "wally-cinematic-story-idea-generator@2026-09-19-v1.2-four-act-ten-sequences",
    "wally-cinematic-helper": "wally-cinematic-helper@2026-12-21-v6.0-director",
    "wally-cinematic-screenplay-writer": "wally-cinematic-screenplay-writer@2026-10-30-v2.4-performance-camera-handoff",
    "wally-cinematic-asset-designer": "wally-cinematic-asset-designer@2026-12-25-v3.19-asset-toolbox",
    "wally-cinematic-camera-designer": "wally-cinematic-camera-designer@2026-12-21-v1.6-video-prompt",
    "wally-cinematic-performance-designer": "wally-cinematic-performance-designer@2026-12-21-v1.1-video-prompt",
    "wally-cinematic-visual-style-extractor": "wally-cinematic-visual-style-extractor@2026-09-14-v1.7-optional-artifacts",
    "wally-cinematic-sound-designer": "wally-cinematic-sound-designer@2026-11-29-v1.0-post-sfx-transition",
}

README_VERSIONS = {
    VIDEO: "V1.0",
    "wally-cinematic-story-idea-generator": "V1.2",
    "wally-cinematic-helper": "V6.0",
    "wally-cinematic-screenplay-writer": "V2.4",
    "wally-cinematic-asset-designer": "V3.19",
    "wally-cinematic-camera-designer": "V1.6",
    "wally-cinematic-performance-designer": "V1.1",
    "wally-cinematic-visual-style-extractor": "V1.7",
    "wally-cinematic-sound-designer": "V1.0",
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
        "higgsfield-" + "fight-scene",
        "wally-cinematic-" + "fight-scene",
        "近身打斗技能",
        "wally-" + "storyboard-designer",
        "wally-cinematic-" + "storyboard-designer",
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
    blender_kwarg = re.compile(r"\b(?:u_|v_)?" + RETIRED_UNIT_FRAGMENT + r"ments=")
    for path in files:
        relative = path.relative_to(root).as_posix()
        if RETIRED_UNIT_FRAGMENT in relative.casefold():
            fail(errors, f"retired story-unit token remains in path: {relative}")
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in TEXT_FILENAMES:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if relative.endswith("wally-cinematic-asset-designer/scripts/whitebox.py"):
            text = blender_kwarg.sub("", text)
        if RETIRED_UNIT_FRAGMENT in text.casefold():
            fail(errors, f"retired story-unit token remains in file: {relative}")


def check_module_contracts(skills: Path, errors: list[str]) -> None:
    helper_root = skills / HELPER
    helper = (helper_root / "SKILL.md").read_text(encoding="utf-8")
    for ref_name in ("workflow-guide.md", "production.md", "video-prompt.md"):
        if f"references/{ref_name}" not in helper or not (helper_root / "references" / ref_name).is_file():
            fail(errors, f"Helper reference is missing or undiscoverable: {ref_name}")
    for retired in ("requirements-ledger.md", "blind-review-gates.md", "pollution-check.md",
                    "artifact-compatibility.md", "fallback-advisor-mode.md", "sync-provenance.md"):
        if (helper_root / "references" / retired).exists() or retired in helper:
            fail(errors, f"Helper retains retired reference: {retired}")
    for role in ("wally-cinematic-asset-designer", VIDEO, "wally-cinematic-sound-designer"):
        if role not in (helper_root / "references/workflow-guide.md").read_text(encoding="utf-8"):
            fail(errors, f"Helper workflow missing role: {role}")
    if "明确授权" not in (helper_root / "references/production.md").read_text(encoding="utf-8"):
        fail(errors, "Helper must retain explicit authorization for paid generation")
    for path in iter_skill_files(skills):
        if path.suffix not in (".md", ".yaml"):
            continue
        body = path.read_text(encoding="utf-8")
        owner = path.relative_to(skills).parts[0]
        for alias in ALIASES:
            if alias in body and owner != alias:
                fail(errors, f"{path}: route work to {VIDEO}, not the legacy alias {alias}")
        if "分镜技能" in body:
            fail(errors, f"{path}: retired storyboard handoff")
    try:
        errors.extend(check_copies(skills.resolve()))
    except (OSError, ValueError) as exc:
        fail(errors, str(exc))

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
        for token in (VIDEO, "对白和旁白原文", "改动措辞时回到剧本")
    ):
        fail(errors, "Screenplay dialogue ownership boundary with Video Prompt is missing")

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

    camera_root = skills / VIDEO
    entry = (camera_root / "SKILL.md").read_text(encoding="utf-8")
    for reference in REFERENCES:
        if f"references/{reference}" not in entry:
            fail(errors, f"Video Prompt reference is not discoverable: {reference}")
    for phrase in ("只检查时", "局部修改沿用原稿格式", "按需选栏目", "用户指定的格式优先", "付费生成另行确认"):
        if phrase not in entry:
            fail(errors, f"Video Prompt is missing: {phrase}")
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
        "镜头专属参数仅在原本指定的镜头生效",
        "### 组装检查",
        "分镜给出的机位、景别与朝向已写进对应 SHOT",
        "**地点空间：**",
        "绑定场景参考时",
        "画幅按项目需要选用",
        "项目选择下列风格时",
        "沿用已确认的时间精度和帧边界",
        "画面里有明亮的实际光源时",
    ):
        if phrase not in camera_contract:
            fail(errors, f"Camera contract is missing: {phrase}")

    camera_troubleshooting = (camera_root / "references/camera-troubleshooting.md").read_text(encoding="utf-8")
    if "对应视角素材" in camera_troubleshooting:
        fail(errors, "Camera troubleshooting retains retired multi-angle phrase")
    for forbidden_style in ("默认使用 2.39:1", "MEGA-REAL", "NOBODY can tell", "不写汗液、汗湿描写"):
        if forbidden_style in camera_contract:
            fail(errors, f"Camera contract retains deprecated phrase: {forbidden_style}")
    camera_granularity = (camera_root / "references/granularity.md").read_text(encoding="utf-8")
    if "仅在剧情或用户明确要求时写入" not in camera_granularity:
        fail(errors, "Camera granularity lacks conditional sweat-detail wording")

    fields = (camera_root / "references/performance-fields.md").read_text(encoding="utf-8")
    if "逐拍表演直接写入 THE SHOT" not in fields or "已有明确要求时直接交稿" not in fields:
        fail(errors, "Performance delivery must support direct revisions in THE SHOT")
    review = (camera_root / "references/review.md").read_text(encoding="utf-8")
    for phrase in ("跨切点对白", "交接道具", "听者反应"):
        if phrase not in review:
            fail(errors, f"Video review coverage missing: {phrase}")

    sound_root = skills / "wally-cinematic-sound-designer"
    sound_entry = (sound_root / "SKILL.md").read_text(encoding="utf-8")
    for token in ("references/cues.md", "references/examples.md", "references/music-transition.md", VIDEO):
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

    for retired in (
        "higgsfield-fight-scene",
        "wally-cinematic-fight-scene",
        "story-idea-generator",
        "wally-helper",
        "wally-screenplay-writer",
        "wally-storyboard-designer",
        "wally-cinematic-storyboard-designer",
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

    for retired in (
        "references/preview.md",
        "references/codex-image-generation.md",
        "templates/preview-prompt.md",
        "examples/preview-documentary.md",
        "types/multi-angle.md",
        "types/multi-angle-2x2.md",
        "types/csxx.md",
        "types/pxx-state.md",
        "assets/pxx-layout-board.png",
        "assets/pxx-layout-board.svg",
    ):
        if (skills / "wally-cinematic-asset-designer" / retired).exists():
            fail(errors, f"Asset retains retired resource {retired}")

    asset_root = skills / "wally-cinematic-asset-designer"
    asset_entry = (asset_root / "SKILL.md").read_text(encoding="utf-8")
    for heading in ("### 角色与生物", "### 场景与空间", "### 道具", "### 场次预演与单帧"):
        if heading not in asset_entry:
            fail(errors, f"Asset V3.19 category heading missing: {heading}")
    whitebox_doc = (asset_root / "types/whitebox-video.md").read_text(encoding="utf-8")
    for wb_phrase in (
        "圆柱",
        "球",
        "不同纯色",
        "Blender",
        "../scripts/whitebox.py",
        "Blocking",
        "无音轨",
    ):
        if wb_phrase not in whitebox_doc:
            fail(errors, f"Asset V3.19 whitebox previs contract is missing: {wb_phrase}")
    if not (asset_root / "scripts/whitebox.py").is_file():
        fail(errors, "Asset V3.19 Blender helper scripts/whitebox.py is missing")
    asset_policy_text = (asset_root / "agents/openai.yaml").read_text(encoding="utf-8")
    for policy_phrase in (
        "voice references",
        "dynamic character/prop references",
        "local 3D whitebox previs videos",
    ):
        if policy_phrase not in asset_policy_text:
            fail(errors, f"Asset V3.19 openai.yaml is missing {policy_phrase}")
    cxx_board = asset_root / "assets/cxx-layout-board.png"
    if not cxx_board.is_file() or cxx_board.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
        fail(errors, "Asset V3.19 PNG layout board missing or invalid: assets/cxx-layout-board.png")
    cxx_svg = (asset_root / "assets/cxx-layout-board.svg").read_text(encoding="utf-8")
    if "中性人台三栏布局参考底板" not in cxx_svg or "stroke-dasharray" in cxx_svg:
        fail(errors, "Asset V3.19 cxx-layout-board.svg must be the borderless mannequin board")
    if (asset_root / "templates/dynamic-character-reference-10s 2.txt").exists():
        fail(errors, "Asset retains duplicate dynamic-character-reference-10s 2.txt")

    contracts_text = (asset_root / "references/contracts.md").read_text(encoding="utf-8")
    for phrase in ("单一状态图", "新状态替代而非叠加基础图", "均匀柔和的摄影棚参考光"):
        if phrase not in contracts_text:
            fail(errors, f"Asset V3.19 contracts.md missing: {phrase}")
    exec_doc = (asset_root / "references/image-generation-execution.md").read_text(encoding="utf-8")
    if "<主编号>[_<状态>][-ref]_r<轮次>_v<版本>.<ext>" not in exec_doc:
        fail(errors, "Asset V3.19 image-generation-execution.md missing unified filename pattern")
    voxx_doc = asset_root / "types/voxx.md"
    if not voxx_doc.is_file():
        fail(errors, "Asset V3.19 VOxx voice reference contract is missing")
    else:
        voxx_text = voxx_doc.read_text(encoding="utf-8")
        for phrase in ("12–20 秒", "纯净干声", "wally-cinematic-sound-designer"):
            if phrase not in voxx_text:
                fail(errors, f"Asset V3.19 VOxx contract missing: {phrase}")
    pxx_ref_doc = asset_root / "types/pxx-ref.md"
    if not pxx_ref_doc.is_file():
        fail(errors, "Asset V3.19 Pxx-ref dynamic prop contract is missing")
    else:
        pxx_ref_text = pxx_ref_doc.read_text(encoding="utf-8")
        for phrase in ("5–10 秒", "P01_damaged-ref", "驱动方式"):
            if phrase not in pxx_ref_text:
                fail(errors, f"Asset V3.19 Pxx-ref contract missing: {phrase}")

    visual_skill = (skills / "wally-cinematic-visual-style-extractor/SKILL.md").read_text(encoding="utf-8")
    visual_templates = (skills / "wally-cinematic-visual-style-extractor/references/style-extraction-templates.md").read_text(encoding="utf-8")
    if VIDEO not in visual_skill:
        fail(errors, "Visual Style needs a Video Prompt handoff")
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
