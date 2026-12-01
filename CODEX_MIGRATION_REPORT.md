# Codex migration report

## Scope and inventory

The work stayed on the existing `codex-compatible` branch. The initial working tree had two untracked files, `CODEX_PLUGIN_MIGRATION.md` and a root `.DS_Store`. Both were preserved.

The repository contained six Claude Code plugins and six Gemini CLI extensions, with a Claude marketplace and six Gemini context files. Both sets of packages were produced from 44 canonical Agent Skills and 18 canonical Markdown commands. All source manifests agree on plugin names, descriptions and versions. The Claude manifests provide MC Dean’s attribution and the MIT identifier, and the repository contains the license text and the research bibliography.

| Source component | Count | Migration status | Codex result |
| --- | ---: | --- | --- |
| Canonical domain skills | 44 | Compatible as-is | Byte-for-byte copies in the corresponding package. Automatic skill selection remains available. |
| Markdown slash commands and generated copies | 18 per source platform | Adaptation required | Independently invocable workflow skills with original procedures, input guidance and bundled skill links. |
| Manifests | 6 Claude, 6 Gemini | Adaptation required | Six Codex compatibility manifests with the same identities and releases. |
| Marketplace catalogs | 1 Claude | Adaptation required | Six validated Codex entries in [the template](./CODEX_MARKETPLACE.example.json). Repository discovery awaits approval for placement. |
| Gemini `GEMINI.md` imports | 6 files, 44 imports | Alternative available | On-demand Codex skill discovery and explicit workflow dependency reads. Gemini’s eager context imports have no equivalent in these packages. |
| Research, reference and license files | 3 root files | Compatible as-is | The bibliography and research remain repository documentation. Each Codex package carries the full MIT license. |
| Build tooling | 1 Python builder, 1 Git hook, 1 CI workflow | Adaptation required | Extend existing generation and drift checks to Codex. The Git pre-commit hook is development tooling. |
| Native command argument hint | 18 Claude hints | Alternative available | Preserved in the Codex description, usage section and default prompt. Native slash argument completion has no equivalent in the selected layout. |
| Actual plugin installation and model execution | 6 packages | Not yet verified | Manual test cases are below. |

The source had no plugin MCP configuration, bundled servers, credential requirements, runtime hooks, custom agent definitions, permissions, executable skill helpers, skill-local assets or cross-plugin dependencies. The orchestration workflows design agent systems as an output. They don’t start subagents. The workflow prompts describe guardrails and approval gates for the target product. Enforcement belongs to that product’s implementation.

## Before and after

| Before | After |
| --- | --- |
| `skills/<plugin>/<skill>/SKILL.md` | Same canonical domain skills |
| `commands/<plugin>/<command>.md` | Same canonical workflow source |
| `.claude-plugin/marketplace.json` | Same Claude marketplace |
| `claude-plugin/<plugin>/{.claude-plugin/plugin.json,README.md,skills/,commands/}` | Same Claude plugins and generated content |
| `gemini-extension/<plugin>/{gemini-extension.json,GEMINI.md,README.md,skills/,commands/}` | Same Gemini extensions and generated content |
| Codex package absent | `codex-plugin/<plugin>/{.codex-plugin/plugin.json,LICENSE,skills/}` |
| Codex workflow absent | `codex-plugin/<plugin>/skills/<command>/{SKILL.md,agents/openai.yaml}` |
| Codex catalog absent | `CODEX_MARKETPLACE.example.json` at the repository root. The discoverable destination is `.agents/plugins/marketplace.json`. |

The standalone macOS CLI reports `0.172.0`. Its release source implements portable root manifests and compatibility manifests. The installed desktop app is `26.519.41501`, with bundled CLI `0.133.0-alpha.1`. Its bundled plugins use `.codex-plugin/plugin.json`, and the packaged binary includes the compatibility manifest marker. The portable v1 schema URI is absent from that binary. The migration uses one compatibility manifest per plugin to target both installed engines. Skill Creator guided the workflow authoring and metadata. Plugin Creator was absent from the available skills and checked local bundles, so packaging used the official file format directly. [OpenAI packaging guide](https://developers.openai.com/plugins/build/plugins) · [Codex 0.172.0 manifest loader](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core-plugins/src/manifest.rs) · [Claude migration guide](https://developers.openai.com/plugins/guides/submit-claude-plugin)

### Representative configuration

The `evaluation` package continues to use version `1.0.0`, the original description, MC Dean’s attribution and MIT licensing. Its [Claude manifest](./claude-plugin/evaluation/.claude-plugin/plugin.json) uses the Claude skills convention. Its [Codex manifest](./codex-plugin/evaluation/.codex-plugin/plugin.json) declares `"skills": "./skills/"` and supplies the display name, description and developer to the client. This manifest serves local distribution. Public directory submission has separate requirements. [Codex manifest field reference](https://developers.openai.com/plugins/deploy/submission#manifest-fields)

The [original command](./commands/evaluation/create-rubric.md) has a `description` and `argument-hint`. The [converted skill](./codex-plugin/evaluation/skills/create-rubric/SKILL.md) includes this input and its three sibling skill paths before the original procedure.

```text
$evaluation:create-rubric [AI feature or output type to build a rubric for]
```

Its [Codex workflow metadata](./codex-plugin/evaluation/skills/create-rubric/agents/openai.yaml) carries the default prompt and keeps the workflow explicit.

```yaml
interface:
  default_prompt: "$evaluation:create-rubric [AI feature or output type to build a rubric for]"
policy:
  allow_implicit_invocation: false
```

The [Claude catalog](./.claude-plugin/marketplace.json) uses entries such as `"source": "./claude-plugin/evaluation"`. The [Codex catalog template](./CODEX_MARKETPLACE.example.json) uses `"source": {"source": "local", "path": "./codex-plugin/evaluation"}` with `AVAILABLE` installation and `ON_INSTALL` authentication policy metadata. These packages have no connector to authenticate. [Marketplace metadata](https://developers.openai.com/plugins/build/plugins#marketplace-metadata)

## Workflow mapping

Each row maps the Claude command and its same-named Gemini TOML workflow to Codex. All workflows require a target, which can come from the current message, attachments or project context. The final column names skills bundled in the same plugin. The Codex entrypoint and metadata are under `codex-plugin/<plugin>/skills/<command>/SKILL.md` and `codex-plugin/<plugin>/skills/<command>/agents/openai.yaml`.

| Claude command | Codex skill | Expected input | Bundled dependencies |
| --- | --- | --- | --- |
| `/ai-alignment-reasoning:design-guardrails` | `$ai-alignment-reasoning:design-guardrails` | AI feature or product to design guardrails for | `harm-anticipation`, `value-specification`, `guardrail-design`, `transparency-patterns`, `escalation-design`, `consent-and-agency` |
| `/ai-alignment-reasoning:red-team` | `$ai-alignment-reasoning:red-team` | AI feature or product to red-team | `harm-anticipation`, `guardrail-design`, `transparency-patterns`, `consent-and-agency`, `bias-detection-design` |
| `/ai-alignment-reasoning:write-policy` | `$ai-alignment-reasoning:write-policy` | Product or organisation to write AI policy for | `value-specification`, `guardrail-design`, `transparency-patterns`, `consent-and-agency`, `harm-anticipation`, `escalation-design`, `bias-detection-design` |
| `/design-agent-orchestration:design-oversight` | `$design-agent-orchestration:design-oversight` | Agentic system or AI workflow to design oversight for | `human-in-the-loop`, `observability-design`, `failure-recovery` |
| `/design-agent-orchestration:design-workflow` | `$design-agent-orchestration:design-workflow` | User goal or task that requires multiple agents | `task-decomposition`, `agent-role-design`, `handoff-protocols`, `state-management`, `human-in-the-loop`, `failure-recovery`, `observability-design` |
| `/design-agent-orchestration:map-agents` | `$design-agent-orchestration:map-agents` | Multi-agent system or agentic product to map | `agent-role-design`, `handoff-protocols`, `human-in-the-loop`, `state-management`, `task-decomposition`, `failure-recovery` |
| `/evaluation:create-rubric` | `$evaluation:create-rubric` | AI feature or output type to build a rubric for | `output-quality-rubrics`, `task-success-metrics`, `failure-taxonomy` |
| `/evaluation:design-benchmark` | `$evaluation:design-benchmark` | AI product or feature to design benchmarks for | `output-quality-rubrics`, `longitudinal-measurement`, `task-success-metrics`, `user-satisfaction-signals`, `failure-taxonomy`, `comparative-evaluation` |
| `/evaluation:run-evaluation` | `$evaluation:run-evaluation` | AI feature to evaluate, and optionally paste sample outputs | `output-quality-rubrics`, `task-success-metrics`, `failure-taxonomy`, `user-satisfaction-signals`, `heuristic-evaluation-ai` |
| `/model-interaction-design:audit-interaction` | `$model-interaction-design:audit-interaction` | Description of AI interaction to audit, or paste a conversation transcript | `conversation-patterns`, `mixed-initiative-flow`, `feedback-loops`, `progressive-disclosure`, `context-window-design` |
| `/model-interaction-design:design-conversation` | `$model-interaction-design:design-conversation` | Feature or task description | `conversation-patterns`, `mixed-initiative-flow`, `multimodal-orchestration`, `feedback-loops`, `progressive-disclosure` |
| `/model-interaction-design:map-initiative` | `$model-interaction-design:map-initiative` | AI-powered workflow or feature to map | `mixed-initiative-flow`, `feedback-loops` |
| `/prompt-architecture:audit-prompt` | `$prompt-architecture:audit-prompt` | Paste the prompt to audit, or describe where to find it | `system-prompt-structure`, `constraint-specification`, `few-shot-patterns`, `context-engineering`, `prompt-versioning` |
| `/prompt-architecture:build-chain` | `$prompt-architecture:build-chain` | Complex task that requires multiple prompt steps | `chain-of-thought-design`, `system-prompt-structure`, `constraint-specification`, `template-design`, `few-shot-patterns`, `context-engineering` |
| `/prompt-architecture:design-prompt` | `$prompt-architecture:design-prompt` | AI feature or product to design a system prompt for | `system-prompt-structure`, `constraint-specification`, `few-shot-patterns`, `context-engineering`, `prompt-versioning` |
| `/system-behavior-shaping:calibrate-tone` | `$system-behavior-shaping:calibrate-tone` | Product or AI persona to calibrate tone for | `tone-calibration`, `behavioral-consistency`, `cultural-adaptation` |
| `/system-behavior-shaping:design-persona` | `$system-behavior-shaping:design-persona` | Product, feature, or context to design the persona for | `persona-architecture`, `tone-calibration`, `domain-voice`, `emotional-design`, `error-personality`, `behavioral-consistency` |
| `/system-behavior-shaping:stress-test` | `$system-behavior-shaping:stress-test` | AI persona specification to stress-test | `emotional-design`, `tone-calibration`, `cultural-adaptation`, `error-personality`, `behavioral-consistency` |

The canonical Markdown commands use no positional substitutions, model overrides or tool allowlists. In Gemini the generator appends the platform’s `{{args}}` substitution. Codex receives input through the conversation and asks for an essential target if it cannot identify one. The prompt template is input guidance, and the skill picker is the documented fallback for attaching the skill. The packaged instructions tell Codex to report a missing dependency path and stop.

## Files changed

| Change | Paths | Reason |
| --- | --- | --- |
| Added | `codex-plugin/<plugin>/.codex-plugin/plugin.json` (6) | Codex package discovery and metadata |
| Added | `codex-plugin/<plugin>/LICENSE` (6) | Include the original copyright and MIT terms with each install |
| Added | `codex-plugin/<plugin>/skills/<domain-skill>/SKILL.md` (44) | Package original domain skills |
| Added | `codex-plugin/<plugin>/skills/<command>/SKILL.md` (18) | Preserve the workflows with Codex input and dependency handling |
| Added | `codex-plugin/<plugin>/skills/<command>/agents/openai.yaml` (18) | Preserve explicit invocation and input guidance |
| Added | [`CODEX_MARKETPLACE.example.json`](./CODEX_MARKETPLACE.example.json) | Prepare the six marketplace entries for approved activation |
| Added | [`CODEX.md`](./CODEX.md), [`CODEX_MIGRATION_REPORT.md`](./CODEX_MIGRATION_REPORT.md) | Document setup, use, test evidence and limitations |
| Added | [`.gitignore`](./.gitignore) | Exclude Finder metadata that could be staged with generated Codex files |
| Modified | [`scripts/build.py`](./scripts/build.py) | Generate Codex packages from the existing sources and check local workflow dependencies and names |
| Modified | [`.githooks/pre-commit`](./.githooks/pre-commit), [`.github/workflows/build-check.yml`](./.github/workflows/build-check.yml) | Include Codex output and untracked generated files in the existing drift checks |
| Modified | [`README.md`](./README.md), [`CONTRIBUTING.md`](./CONTRIBUTING.md) | Link the Codex guide and document the third generated package layer |
| Removed | None | Existing package and source files were preserved |

The original README has a dangling `examples/error-states-walkthrough.md` link. The original example file is absent and the migration does not depend on it.

## Compatibility and validation

| Client or feature | Documented or inspected support | Result |
| --- | --- | --- |
| Codex CLI, macOS | Installed 0.172.0 help exposes marketplace and plugin commands. Release source confirms plugin-qualified names. | **PASS** for installed help and source inspection. **NOT RUN** for installation, picker and invocation. |
| Codex desktop, macOS | Installed bundle inspected. Bundled manifests use the selected format. Current documentation describes repo marketplaces and the desktop Plugins Directory. | **PASS** for bundle inspection. **NOT RUN** for UI discovery, installation and workflow execution. |
| Codex CLI and desktop, Windows | Native client support is documented. Package paths use relative forward-slash paths and Windows-safe filenames. Package use requires no shell script or Python. | **PASS** for static portability checks. **NOT RUN** on Windows. |
| Codex IDE extension | Current plugin documentation excludes native plugins and the skill guide documents project-local skills. | **NOT APPLICABLE** for native plugin installation. **NOT RUN** for the documented standalone fallback. |
| Claude Code and Gemini CLI | Original package files and generation retained. | **PASS** for source preservation and byte-for-byte rebuild. **NOT RUN** for client workflows. |

The client documentation and release source describe these behaviors. [Plugins by surface](https://learn.chatgpt.com/docs/plugins#use-plugins-from-a-supported-surface) · [Windows Codex](https://learn.chatgpt.com/docs/windows/windows-sandbox) · [Local skill discovery](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) · [Codex 0.172.0 skill namespaces](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/ext/skills/src/loader/namespace.rs)

| Check | Result | Evidence |
| --- | --- | --- |
| JSON syntax and documented local manifest and catalog fields | **PASS** | Six JSON manifests match source identities and versions. All six unique catalog entries resolve to the correct package from the repository root. Validated against the documented field shapes and the release parsers. |
| YAML, skill names and invocation policies | **PASS** | Ruby Psych parsed all 62 skill headers and 18 metadata files. Names match folders and are unique. The 18 default prompts preserve the original hints and all workflows are explicit-only. Domain skills have no new invocation policy. |
| Source coverage and install-relative files | **PASS** | All 44 skills match byte for byte. The 18 workflow bodies match their originals. Every named dependency resolves within its own package and every package contains the MIT license. Packages contain no symlinks or executable helpers. |
| Python build and Git drift checks | **PASS** | Two full builds in a temporary directory matched all three package layers byte for byte. A missing dependency and a colliding workflow name each stopped generation before replacing the affected Codex skills. Python syntax, CI YAML, shell syntax and `git diff --check` passed. |
| Skill Creator’s bundled validator | **NOT RUN** | The installed system Python lacks PyYAML. Ruby Psych and the static checks above covered syntax and required metadata without installing dependencies. |
| Repository catalog activation | **NOT RUN** | Automatic approval review blocked writing `.agents/plugins/marketplace.json` because the file would be discoverable by Codex. The catalog remains a validated template. |
| Discovery, installation, invocation, missing input and workflow output | **NOT RUN** | No marketplace registration, user configuration change, installation or model call was performed. |
| Agent, MCP and runtime hook behavior | **NOT APPLICABLE** | No corresponding components to migrate or exercise. |

The existing Git hook and builder were inspected before execution of the builder in a temporary directory. The Codex packages contain only manifests, license text, Markdown and workflow metadata. The secret-pattern scan found no credential material in the inspected scope. `red-team` defaults to simulated scenarios and distinguishes them from authorised live findings. `run-evaluation` distinguishes illustrative scores from measured results. No user configuration, trust settings or account data were edited.

## Manual verification after approval

1. Approve placement of the catalog at `.agents/plugins/marketplace.json`, or use the copy instructions in [the Codex guide](./CODEX.md#make-the-marketplace-available). Run `codex plugin marketplace list` at the repository root and confirm `ai-design-skills-codex` resolves to this repository. Run `codex plugin list --marketplace ai-design-skills-codex --available --json` and confirm all six entries and their expected versions.
2. With installation approved, run `codex plugin add evaluation@ai-design-skills-codex`. If a test project outside the source repo needs to resolve the marketplace, register the local folder from the repo root with `codex plugin marketplace add .`. For a Git test, use `codex plugin marketplace add futarieee/ai-design-skills --ref codex-compatible` only after the catalog and packages are committed and pushed with approval.
3. Open a fresh Codex CLI session in a separate test project. Type `$` or use `/skills` to select `evaluation:create-rubric`. Invoke it for a library help chatbot that answers borrowing and renewal questions. Check for dimensions with 1–5 anchors, weights and a score formula, failure mapping, five calibration examples and evaluator instructions. Confirm the three supporting skills resolve from the installed package.
4. In a fresh chat with no relevant project context, select `evaluation:create-rubric` by itself. Expect a question about the feature or output before the rubric is drafted. In another fresh chat, invoke `evaluation:output-quality-rubrics` and ask for advice on rating the accuracy of library chatbot answers. Check that it loads as an ordinary skill. Ask the same question without a mention and confirm the explicit-only workflow is absent from automatic routing.
5. Invoke `evaluation:run-evaluation` for the library chatbot and supply a small policy and two synthetic responses, such as a three-week loan policy with one correct answer and one answer that states two weeks. Verify that measured scores cite the supplied responses and that unavailable satisfaction signals are identified. To test the missing dependency path without editing the plugin cache, use a disposable standalone copy of `create-rubric` with its `failure-taxonomy` sibling omitted and verify that the workflow reports the missing path.
6. Repeat discovery and one workflow in a new desktop Codex chat using the skill mention picker. Repeat installation and invocation on Windows with PowerShell and the desktop app. In the IDE extension, use [the standalone setup](./CODEX.md#standalone-skills-for-the-ide-extension) and check explicit selection and sibling path resolution.
7. For a configured Git source, verify `codex plugin marketplace upgrade ai-design-skills-codex` against the approved ref. For a local source, restart after refreshing the files and check an updated skill in a new session. Remove the test plugin with `codex plugin remove evaluation@ai-design-skills-codex`. If a marketplace source was registered for this test, remove it with `codex plugin marketplace remove ai-design-skills-codex`.

Repository catalog activation, marketplace registration, plugin installation, commits, pushes and publication require approval for agent execution. No commits, pushes or publication were performed.
