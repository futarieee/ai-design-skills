# AI Design Skills for Codex

The six packages in [`codex-plugin/`](./codex-plugin/) contain 44 domain skills and 18 workflows. Install the packages you need independently. All workflow dependencies are bundled with their own plugin.

## Make the marketplace available

The [marketplace template](./CODEX_MARKETPLACE.example.json) contains all six entries. To activate it for this repository, place a copy at `.agents/plugins/marketplace.json`. Codex can then discover it when you open the repository. This step was left pending approval during the migration.

On macOS, run these commands from the repository root once you decide to enable repository discovery.

```sh
mkdir -p .agents/plugins
cp -n CODEX_MARKETPLACE.example.json .agents/plugins/marketplace.json
```

On Windows, use PowerShell.

```powershell
New-Item -ItemType Directory -Path .agents/plugins -Force | Out-Null
if (-not (Test-Path .agents/plugins/marketplace.json)) {
    Copy-Item CODEX_MARKETPLACE.example.json .agents/plugins/marketplace.json
}
```

If the destination already contains a catalog, preserve its existing entries and review the two catalogs before merging. The plugin paths are relative to the repository root. [OpenAI packaging guide](https://developers.openai.com/plugins/build/plugins#marketplace-metadata)

## Install in Codex CLI

From the repository root, list the discoverable marketplace and its packages. Run `codex` and open `/plugins` for interactive browsing.

```sh
codex plugin marketplace list
codex plugin list --marketplace ai-design-skills-codex --available --json
codex plugin add evaluation@ai-design-skills-codex
```

For discovery and installation from other directories, register the local folder from the repository root. This adds a source to your Codex configuration.

```sh
codex plugin marketplace add .
```

A local source follows the checkout folder. Use a dedicated worktree or register a Git ref if you move between branches in that checkout. The Git ref must contain the activated catalog and all six package directories. After the ref has been committed and pushed with approval, register it with the following command.

```sh
codex plugin marketplace add futarieee/ai-design-skills --ref codex-compatible
```

Register one source for this marketplace name at a time. [Codex CLI reference](https://learn.chatgpt.com/docs/cli/reference#codex-plugin)

## Install in the desktop app

Open the repository as a local Codex project and restart the desktop app after the catalog is in place. Open **Plugins**, select **AI Design Skills**, then select a package and install it with the plus button. If you registered the source through the CLI, look for the same marketplace after restarting. Start a fresh Codex chat to use an installed skill. [OpenAI plugin guide](https://learn.chatgpt.com/docs/plugins#use-and-install-plugins)

## Use a workflow or domain skill

In a fresh Codex session, type `$` or open `/skills` in the CLI and select the installed skill. In the desktop composer, select the skill from the mention picker. If a pasted mention stays plain text, choose the matching entry in the picker so the client attaches the skill. Use the package and skill name to distinguish similar entries. [Codex skill invocation](https://learn.chatgpt.com/docs/build-skills#how-chatgpt-and-codex-use-skills)

For example, with the `evaluation` plugin installed, enter this as a Codex prompt.

```text
$evaluation:create-rubric for a library help chatbot that answers borrowing and renewal questions
```

Include the target in the prompt, attach the relevant material, or point to its location in the project. The target is required. `run-evaluation` also accepts optional sample outputs. You can invoke domain skills directly, for example `$evaluation:output-quality-rubrics`, or describe a task and let Codex select a domain skill. The [workflow mapping](./CODEX_MIGRATION_REPORT.md#workflow-mapping) lists all invocation names and inputs.

## Refresh or remove

For a local source, update or rebuild the files in the registered folder, then restart the client. For a Git source, refresh the committed snapshot with `codex plugin marketplace upgrade ai-design-skills-codex`. Run `codex plugin list --marketplace ai-design-skills-codex --json` to inspect installed packages. If an installed copy is stale, remove and add that plugin again, then start a new session.

```sh
codex plugin remove evaluation@ai-design-skills-codex
```

You can also uninstall from **Plugins** in the desktop app or `/plugins` in CLI. After removing the installed packages you no longer need, remove the registered source if you added one.

```sh
codex plugin marketplace remove ai-design-skills-codex
```

For repository-only discovery, remove the repo catalog or its entries when you want to hide them. A registered source and an installed package have separate lifecycles. [Codex CLI reference](https://learn.chatgpt.com/docs/cli/reference#codex-plugin-marketplace)

## Standalone skills for the IDE extension

Use project-local skills in the IDE extension. The desktop app and CLI provide the native plugin install flow. [Plugin support by client](https://learn.chatgpt.com/docs/plugins#use-plugins-from-a-supported-surface)

For domain guidance, copy the desired skill folder from `codex-plugin/<plugin>/skills/` into `<your-project>/.agents/skills/`. To use a complete workflow, copy its folder and every supporting skill it links to into the same destination, so the relative paths still resolve. Keep the workflow's `agents/openai.yaml` and replace the qualified mention in its `default_prompt` and `SKILL.md` with its standalone mention, such as `$create-rubric`. Keep the edits in the project copy and regenerate those copies from the packages when you update.

The collection's 62 skill names are distinct. Before copying, check for a matching installed skill name and avoid loading both forms of the collection in the same client. For a third-party name collision, use a separate project or prefix the local folder and frontmatter name with `ai-design-skills-`, updating the standalone mentions and any relative links to it. Restart the extension if needed and use `/skills` or `$` to select the workflow. Standalone skills carry the instructions and invocation policy. Marketplace installation, updates, and plugin namespaces are managed by the native packages. [Local skill discovery](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)
