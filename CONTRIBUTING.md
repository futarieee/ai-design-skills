# Contributing to AI Design Skills
Thanks for your interest in contributing! This collection is open to new skills, commands, and plugins that help designers work with AI products.

## Repo layout

There is one canonical copy of every skill and every command. The Claude, Gemini, and Codex packages are built from those sources by `scripts/build.py` and checked into the repository.

```
skills/<plugin>/<skill-name>/SKILL.md       # ◄ canonical skill (edit here)
commands/<plugin>/<command-name>.md         # ◄ canonical slash command (edit here)

claude-plugin/<plugin>/                     # Claude Code installable layer
├── .claude-plugin/plugin.json
├── README.md
├── skills/<skill-name>/SKILL.md            # generated copy of canonical skill
└── commands/<command-name>.md              # generated copy of canonical command

gemini-extension/<plugin>/                  # Gemini CLI installable layer
├── gemini-extension.json
├── GEMINI.md
├── README.md
├── skills/<skill-name>/SKILL.md            # generated copy of canonical skill
└── commands/<command-name>.toml            # generated TOML wrapper of canonical command

codex-plugin/<plugin>/                      # Codex installable layer
├── .codex-plugin/plugin.json               # generated from Claude identity metadata
├── LICENSE                                 # generated copy of root license
└── skills/
    ├── <skill-name>/SKILL.md                # generated copy of canonical skill
    └── <command-name>/
        ├── SKILL.md                        # generated workflow with input and dependency links
        └── agents/openai.yaml              # generated prompt and explicit invocation policy

CODEX_MARKETPLACE.example.json              # repository marketplace catalog template
scripts/build.py                            # rebuilds all three platform packages
.githooks/pre-commit                        # rebuilds generated packages when inputs change
.github/workflows/build-check.yml           # CI checks generated packages for drift
```

The agent layers are file copies, not symlinks. Earlier iterations of this layout used symlinks, but `claude plugin install` does not preserve symlinks pointing outside the plugin source directory — the cache ends up empty for `skills/` and `commands/`. Materialised copies are the only layout that works against both local-directory and GitHub marketplace installs.

## Adding a Skill
Skills are domain knowledge units (nouns). They teach the agent about a design topic.
1. Create a new directory `skills/<plugin>/<skill-name>/` and put the content in `SKILL.md`.
2. Use YAML frontmatter with `name` and `description`.
3. The folder name must match the `name` field in the frontmatter.
4. Write substantive content — not just definitions, but frameworks, principles, and practical guidance.
```yaml
---
name: skill-name
description: One-line description of the skill.
---
```

Run the build script to copy the new skill into all three platform packages.
```bash
python3 scripts/build.py
```
Commit the regenerated files alongside the canonical source.

## Adding a Command
Commands are workflows (verbs). They chain multiple skills together to accomplish a task.
1. Create a new `.md` file at `commands/<plugin>/<command-name>.md`.
2. Use YAML frontmatter with `description` and `argument-hint`.
3. Commands should only reference skills from their own plugin. Write dependency names in bold, such as `**output-quality-rubrics**`, so the Codex build can resolve the bundled path.
4. Structure commands as step-by-step processes with clear outputs.
```yaml
---
description: What this command does.
argument-hint: "[what the user should provide]"
---
```

Run the build script (or rely on the pre-commit hook):
```bash
python3 scripts/build.py
```
This copies the Markdown into `claude-plugin/<plugin>/commands/`, generates `gemini-extension/<plugin>/commands/<command-name>.toml`, and creates an explicit-only Codex skill at `codex-plugin/<plugin>/skills/<command-name>/`. Commit the regenerated files alongside the source Markdown.

## Adding a Plugin
A plugin is a collection of related skills and commands.
1. Create `skills/<plugin>/` and `commands/<plugin>/` and add content as above.
2. Create `claude-plugin/<plugin>/.claude-plugin/plugin.json` with `name` and `description`.
3. Add `claude-plugin/<plugin>/README.md` with a table of skills and commands.
4. Create `gemini-extension/<plugin>/gemini-extension.json` (with `name`, `version`, `description`, `contextFileName: "GEMINI.md"`).
5. Add `gemini-extension/<plugin>/GEMINI.md` that `@`-includes every skill (`@./skills/<name>/SKILL.md`).
6. Add `gemini-extension/<plugin>/README.md`.
7. Run `python3 scripts/build.py` to build all three packages. Keep the Claude plugin's `name`, `version`, `description`, `author`, and `license` populated because the Codex manifest reuses them.
8. Add the plugin to the root `.claude-plugin/marketplace.json` (`{ "name": "...", "source": "./claude-plugin/<plugin>" }`).
9. Add the plugin to `CODEX_MARKETPLACE.example.json` with `source.path` set to `./codex-plugin/<plugin>`. Keep any activated Codex catalog in sync with the template.
10. Update the root `README.md` plugins table.

## Local setup
To rebuild all three packages before committing, activate the pre-commit hook.
```bash
git config core.hooksPath .githooks
```
The hook runs when staged changes touch `skills/`, `commands/`, Claude plugin identity metadata, `LICENSE`, or `scripts/build.py`. CI checks for tracked and untracked drift in `claude-plugin/`, `gemini-extension/`, and `codex-plugin/`. On Windows, run `py -3 scripts/build.py` from PowerShell or use Python 3 from Git Bash. Plugin use requires no Python or Git hook.

## Guidelines
- Skills should contain original design thinking, not just summaries of existing frameworks.
- Commands should produce concrete, usable design artefacts.
- All content should be written from a design perspective, not an engineering perspective.
- Use British English spelling conventions (artefact, colour, organisation).
- Keep the MIT license on all contributions.

## Code of Conduct
Be kind, be constructive, be design-minded.
