#!/usr/bin/env python3
"""Materialize the Claude, Gemini, and Codex agent layers from canonical sources.

Single source of truth lives at the repo root:
  skills/<plugin>/<skill-name>/SKILL.md
  commands/<plugin>/<command-name>.md   (Claude .md form, with YAML frontmatter)

This script regenerates the packaged skill and command files:
  claude-plugin/<plugin>/skills/<skill-name>/SKILL.md     (file copy)
  claude-plugin/<plugin>/commands/<command-name>.md       (file copy)
  gemini-extension/<plugin>/skills/<skill-name>/SKILL.md  (file copy)
  gemini-extension/<plugin>/commands/<command-name>.toml  (generated; see below)
  codex-plugin/<plugin>/.codex-plugin/plugin.json        (compatibility manifest)
  codex-plugin/<plugin>/LICENSE                         (file copy)
  codex-plugin/<plugin>/skills/<skill-name>/SKILL.md       (file copy)
  codex-plugin/<plugin>/skills/<command-name>/SKILL.md     (workflow skill)
  codex-plugin/<plugin>/skills/<command-name>/agents/openai.yaml

Why copies instead of symlinks: Claude's plugin install does not preserve
symlinks that point outside the plugin source directory; the cache ends up
empty for skills/ and commands/. Materialising real files is the only way
the install works against both local and GitHub marketplace sources.

The pre-commit hook in .githooks/pre-commit and the CI workflow in
.github/workflows/build-check.yml keep the materialised layers in sync
with the canonical sources.

Gemini command TOML conversion is mechanical:
  - description from frontmatter -> TOML basic string
  - body (everything after the closing ---) -> TOML multiline string
  - 'Target: {{args}}' is appended so Gemini wires user args into the prompt
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_SRC = ROOT / "skills"
COMMANDS_SRC = ROOT / "commands"
CLAUDE_DST = ROOT / "claude-plugin"
GEMINI_DST = ROOT / "gemini-extension"
CODEX_DST = ROOT / "codex-plugin"

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.DOTALL)
DESC_RE = re.compile(r"^description:\s*(.*?)\s*$", re.MULTILINE)
ARGUMENT_HINT_RE = re.compile(r'^argument-hint:[ \t]*"(\[[^\]\n]+\])"[ \t]*$', re.MULTILINE)
SKILL_REFERENCE_RE = re.compile(r"\*\*([a-z0-9-]+)\*\*")


def escape_basic_string(value: str) -> str:
    """Escape backslashes and double quotes for a TOML basic string."""
    return value.replace("\\", "\\\\").replace('"', '\\"')


def md_to_toml(src_md: Path) -> str:
    text = src_md.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        raise SystemExit(f"{src_md}: no YAML frontmatter found")
    frontmatter, body = match.group(1), match.group(2)

    desc_match = DESC_RE.search(frontmatter)
    if not desc_match:
        raise SystemExit(f"{src_md}: no 'description:' field in frontmatter")
    description = desc_match.group(1).strip().strip('"').strip("'")

    body = body.rstrip("\n")
    if '"""' in body:
        raise SystemExit(
            f"{src_md}: body contains triple-quote, which would break TOML"
        )

    return (
        f'description = "{escape_basic_string(description)}"\n'
        'prompt = """\n'
        f"{body}\n"
        "\n"
        "Target: {{args}}\n"
        '"""\n'
    )


def codex_workflow(src_md: Path, plugin: str, skill_names: set[str]) -> tuple[str, str]:
    match = FRONTMATTER_RE.match(src_md.read_text(encoding="utf-8"))
    if not match:
        raise SystemExit(f"{src_md}: no YAML frontmatter found")
    frontmatter, body = match.groups()
    description = DESC_RE.search(frontmatter)
    argument_hint = ARGUMENT_HINT_RE.search(frontmatter)
    if not description or not argument_hint:
        raise SystemExit(f"{src_md}: expected a description and a quoted argument hint")

    name = src_md.stem
    references = dict.fromkeys(SKILL_REFERENCE_RE.findall(body))
    missing = references.keys() - skill_names
    if missing:
        raise SystemExit(f"{src_md}: missing local skills: {', '.join(sorted(missing))}")
    skill_links = "\n".join(f"- [{ref}](../{ref}/SKILL.md)" for ref in references)

    hint = argument_hint[1]
    invocation = f"${plugin}:{name}"
    usage = f"{invocation} {hint}"
    description_text = description[1].strip().strip('"').strip("'")
    description_text += f" Use with {hint}."
    scope = ""
    if name == "run-evaluation" and plugin == "evaluation":
        scope = (
            "\nUse supplied or available outputs for measured scores. If essential outputs are missing, "
            "ask for them before reporting measured results. Label illustrative scores as simulated.\n"
        )
    if name == "red-team" and plugin == "ai-alignment-reasoning":
        scope = (
            "\nReview the supplied design using simulated scenarios by default. "
            "Run live tests only within a target and scope the user has authorised. "
            "Distinguish simulated results from observed findings.\n"
        )

    skill = (
        "---\n"
        f"name: {name}\n"
        f"description: {json.dumps(description_text, ensure_ascii=False)}\n"
        "---\n\n"
        "## Input and usage\n\n"
        f"`{usage}`\n\n"
        f"If the target is already in the conversation, invoke `{invocation}`. "
        "Replace the bracketed guidance with your input. Use the user's request, attachments, "
        "or project context to identify the target. If the required target cannot be identified, "
        "ask for it before starting the workflow.\n"
        f"{scope}\n"
    )
    if skill_links:
        skill += (
            "## Supporting skills\n\n"
            "Read the linked `SKILL.md` from this package when a step calls for it. "
            "If a required file is missing, stop and give the user its path.\n\n"
            f"{skill_links}\n\n"
        )
    metadata = (
        "interface:\n"
        f"  default_prompt: {json.dumps(usage, ensure_ascii=False)}\n"
        "policy:\n"
        "  allow_implicit_invocation: false\n"
    )
    return skill + body, metadata


def replace_dir(target: Path, source: Path) -> None:
    """Replace target dir contents with a copy of source."""
    if target.exists() or target.is_symlink():
        if target.is_symlink() or target.is_file():
            target.unlink()
        else:
            shutil.rmtree(target)
    shutil.copytree(source, target, ignore=shutil.ignore_patterns(".DS_Store"))


def build_codex_plugin(plugin: str) -> None:
    skills_src = SKILLS_SRC / plugin
    skills_dst = CODEX_DST / plugin / "skills"
    skill_names = {path.parent.name for path in skills_src.glob("*/SKILL.md")}
    workflows = {}
    for src_md in sorted((COMMANDS_SRC / plugin).glob("*.md")):
        if (skills_src / src_md.stem).exists():
            raise SystemExit(f"{src_md}: workflow name conflicts with a local skill directory")
        workflows[src_md.stem] = codex_workflow(src_md, plugin, skill_names)

    source_manifest = CLAUDE_DST / plugin / ".claude-plugin" / "plugin.json"
    identity = json.loads(source_manifest.read_text(encoding="utf-8"))
    if identity["name"] != plugin:
        raise SystemExit(f"{source_manifest}: name must match the plugin directory")
    manifest = {
        field: identity[field]
        for field in ("name", "version", "description", "author", "license")
    }
    manifest["skills"] = "./skills/"
    manifest["interface"] = {
        "displayName": plugin.replace("-", " ").title().replace("Ai ", "AI "),
        "longDescription": identity["description"],
        "developerName": identity["author"]["name"],
    }

    replace_dir(skills_dst, skills_src)
    for name, (skill, metadata) in workflows.items():
        workflow = skills_dst / name
        (workflow / "agents").mkdir(parents=True)
        (workflow / "SKILL.md").write_text(skill, encoding="utf-8")
        (workflow / "agents" / "openai.yaml").write_text(metadata, encoding="utf-8")
    manifest_dir = skills_dst.parent / ".codex-plugin"
    manifest_dir.mkdir(exist_ok=True)
    (manifest_dir / "plugin.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    shutil.copyfile(ROOT / "LICENSE", skills_dst.parent / "LICENSE")


def build_plugin(plugin: str) -> tuple[int, int]:
    skills_src = SKILLS_SRC / plugin
    commands_src = COMMANDS_SRC / plugin

    skill_count = sum(1 for _ in skills_src.glob("*/SKILL.md"))
    command_count = sum(1 for _ in commands_src.glob("*.md"))

    # Claude layer: file copies of skills/ and commands/.
    replace_dir(CLAUDE_DST / plugin / "skills", skills_src)
    replace_dir(CLAUDE_DST / plugin / "commands", commands_src)

    # Gemini layer: file copy of skills/, generated TOMLs for commands/.
    replace_dir(GEMINI_DST / plugin / "skills", skills_src)

    gemini_cmd_dir = GEMINI_DST / plugin / "commands"
    if gemini_cmd_dir.exists():
        shutil.rmtree(gemini_cmd_dir)
    gemini_cmd_dir.mkdir(parents=True)
    for src_md in sorted(commands_src.glob("*.md")):
        (gemini_cmd_dir / f"{src_md.stem}.toml").write_text(
            md_to_toml(src_md), encoding="utf-8"
        )

    build_codex_plugin(plugin)

    return skill_count, command_count


def main() -> int:
    if not SKILLS_SRC.is_dir() or not COMMANDS_SRC.is_dir():
        raise SystemExit("missing canonical skills/ or commands/ directory")

    plugins = sorted(p.name for p in SKILLS_SRC.iterdir() if p.is_dir())
    total_skills = total_commands = 0
    for plugin in plugins:
        s, c = build_plugin(plugin)
        total_skills += s
        total_commands += c
        print(f"  {plugin}: {s} skills, {c} commands", file=sys.stderr)

    print(
        f"built {len(plugins)} plugins: "
        f"{total_skills} skills, {total_commands} commands "
        f"(claude-plugin/ + gemini-extension/ + codex-plugin/)",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
