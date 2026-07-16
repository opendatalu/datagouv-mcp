# Example Agent Skills for the data.public.lu MCP

This folder contains example **Agent Skills** — reusable instruction packages that teach AI agents specific workflows for working with the `data.public.lu` MCP server. They are optional: the MCP server works standalone, but pairing it with a skill gives an agent step-by-step guidance (which tools to call, in what order, and how to shape the output) for a given task.

## What is an Agent Skill?

Agent Skills are an open, portable format for packaging domain expertise for AI agents, originally introduced by Anthropic and now supported across many agent platforms (Claude, Claude Code, Cursor, Gemini CLI, GitHub Copilot, and others — see the full list at [agentskills.io](https://agentskills.io/home)).

At its simplest, a skill is a folder containing a `SKILL.md` file with:

- **YAML frontmatter** (`name`, `description`) — a short summary the agent keeps loaded at all times so it knows *when* to use the skill.
- **Instructions** — the actual guidance, loaded into context only when the agent decides the skill is relevant to the current task.

Skills can also bundle scripts, reference docs, or templates alongside `SKILL.md`, which the agent reads only as needed. This "progressive disclosure" means an agent can have many skills installed without bloating its context window.

```
skill-name/
├── SKILL.md          # required: metadata + instructions
├── scripts/           # optional: executable code
├── references/         # optional: extra docs the skill can pull in
└── ...
```

Further reading:

- Anthropic engineering post: [Equipping agents for the real world with Agent Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills)
- Open specification and client list: [agentskills.io](https://agentskills.io/home)

> #### A note on trust
>
> Because a skill's instructions can direct an agent to take actions (including calling tools and executing code), only install skills from sources you trust, and review a skill's contents before using it — the same way you would review any code dependency. The skills in this folder are maintained as part of this repository and are reviewed via the normal PR process.

## How skills activate ?

Activation happens automatically, in stages:

1. **Discovery** — at startup, the agent loads only each skill's `name` and `description` into its system prompt. This is the only part of a skill that competes for activation, so the `description` should state both what the skill does and when to use it, in the words a user is actually likely to type.
2. **Activation** — when a task matches a skill's description, the agent reads the full `SKILL.md` into context.
3. **Execution** — the agent follows the instructions, reading or running bundled files (`references/`, `scripts/`) only if the task calls for them.

There's no manual "enable" step per message — it's driven entirely by how well each skill's `description` matches the request.

## When / Why to use a skill ?

Use a skill when a request matches a repeatable, well-defined workflow — for example, automating a multi-step tool sequence (search → inspect → download → analyse), or needing consistent output formatting. For a one-off question or a quick fact lookup, the MCP server's tools alone are usually enough — no skill needed.

## Sample Skills in this folder

| Skill                  | For whom     | What it does                                      |
| ---------------------- | ------------ | ------------------------------------------------- |
| `data-public-lu-mcp` | Everyone     | Search & discover Luxembourg open data            |
| `data-lu-analyst`    | Participants | Download, analyse, chart, and report on a dataset |

### Chaining example

Skills can be used independently or in sequence, when one skill's output is naturally the next skill's input. For example: use `data-public-lu-mcp` to find a relevant dataset, then hand the resulting `resource_id` to `data-lu-analyst` to analyse it and produce a report. This is a usage pattern, not a built-in spec feature — each skill's own instructions describe what it expects as input.

## How to intregrate skills in your agent?

Copy the skill folder into the skills directory of your agent client — for example:

- **Claude.ai / Claude Code**: `~/.claude/skills/`
- **Other clients**: see the client's own docs, linked from [agentskills.io/clients](https://agentskills.io/clients)

Each skill assumes the `datagouv` MCP server (this repo) is connected — see the main [README](../README.md#-connect-your-chatbot-to-the-mcp-server) for connection instructions.

## How to create good skills?

Creating good skills requires practice: clear scope definition, concise instructions, reliable tool workflows, and iterative testing.

Fortunately, there is a dedicated helper skill: `/create-skill`.

Use it when you want to:

- scaffold a new skill folder and `SKILL.md` structure,
- write strong frontmatter (`name`, `description`) so agents can select the skill correctly,
- draft task-focused instructions with clear tool order and output expectations,
- add optional references/templates without overloading the main instructions,
- review and refine the skill before opening a PR.

## Contributing a skill

- One skill per folder, named descriptively (kebab-case).
- Keep `SKILL.md` focused; move long reference material into a `references/` file so it's only loaded when needed.
- Test the skill against the live MCP server before submitting, per this repo's [contributing guidelines](../README.md#-contributing).

---

## Possible Improvements

> #### Note on these examples
>
> These skills are a first pass, not a finished system. 

Some directions worth exploring next:

**General Skill improvements:**

- **Skill authoring workflow**: adopt a repeatable process for creating and refining skills — add example inputs/outputs to each skill, and a lightweight CI job that validates a skill against a small local MCP or mocked tool responses.
- **Explicit I/O contracts**: each `SKILL.md` could include a short `Inputs`/`Outputs` section describing required fields (e.g. `resource_id`, `dataset_id`) and produced artifacts (chart, HTML report path). This would make chaining skills, and testing them, more deterministic.
- **Test fixtures**: small sample CSV/JSON fixtures under `skills/<skill>/tests/fixtures/`, with a smoke test that runs the skill's logic against them and asserts key outputs (e.g. a report file was produced, summary stats look sane).
- **Documented tool contracts**: list the exact MCP tools each skill relies on (e.g. `get_resource_info`, `download_and_parse_resource`) and their expected response shape, with simple mocks for local testing without a live MCP server.
- **Configurable thresholds**: any hard-coded numeric thresholds a skill's analysis logic relies on (e.g. a fixed anomaly-detection cutoff) should be documented with their rationale, and ideally made configurable rather than baked in.
- **Feedback loop**: a lightweight way to log tool errors, fallback usage, or dataset staleness, so maintainers can see where a skill is struggling in practice.

**Specific to `data-public-lu-mcp`:**

- Add worked examples of `search_datasets` queries in multiple languages, with expected result shape and common failure cases, so an agent can retry intelligently.
- A small synonym/language-fallback strategy (e.g. French → English) could reduce failed searches caused by strict keyword matching.
- data.public.lu also harvests external sources like GBIF (biodiversity data) — worth documenting how the skill should handle these differently from natively-published datasets, since their metadata and update cadence differ.
- Document a simple freshness check (e.g. flag datasets with no recent updates) and how the skill should message that to the user.

**Specific to `data-lu-analyst`:**

- Add a clear `Inputs`/`Outputs` block (e.g. required `resource_id`, optional `date_column`, output `report_path`) so integration and testing are simpler.
- If the skill already bundles chart/report templates under `references/'.
- Make the sampling strategy explicit for large datasets (time-ordered vs. random) so analyses stay reproducible.
- Document a fallback path for when `download_and_parse_resource` can't retrieve a file (timeout, unsupported format) — what the skill should tell the user, and what it should try instead.
