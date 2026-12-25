# Skills

Skills are portable, self-contained method packages under `.agents/skills/`. They are not tools,
areas or state, and a skill never enables a tool or invents a record type. The harness discovers
them; `check` validates their package shape. They are methods, not another documentation corpus.

## Shape

```text
.agents/skills/
└── <name>/
    ├── SKILL.md
    ├── references/      optional
    ├── scripts/         optional
    └── assets/          optional
```

- one method per directory, one level only; no nested skills;
- no files at the skills root and no index, README or generated catalog;
- a skill directory holds only `SKILL.md` and the optional `references/`, `scripts/` and `assets/`
  directories;
- resources are created only when they contain files.

## Format

`SKILL.md` starts with frontmatter:

```yaml
---
name: search-workflow
description: Search the local knowledge library and answer from verified chapters.
---
```

The required fields follow the Agent Skills specification:

- `name` matches the directory, is lowercase, uses letters, digits and hyphens, does not start
  or end with a hyphen, has no consecutive hyphens, and is at most 64 characters;
- `description` is required, is not empty, is at most 1024 characters, and must be quoted when it
  contains `: ` (an em dash `—` is the house alternative).

The standard optional fields (`license`, `compatibility`, `metadata`, `allowed-tools`) are
accepted by the format but are not used here. Unknown top-level fields are ignored for forward
compatibility. Skills should normally keep the header to `name` and `description`.

## Body

The body is self-contained:

```text
H1
intro paragraph
## When to use
## When not to use
## Before you start
## Method
## Done when
## Failure modes
[## Example]
[## Resources]
```

`When to use`, `When not to use`, `Before you start`, `Method`, `Done when` and `Failure modes`
are required, in that order. `Method` has at least two numbered steps. `Done when` and
`Failure modes` have at least one bullet each. `Example` may follow `Failure modes`; `Resources`
is optional and, when present, is last. No other H2 is allowed; H3 is allowed only inside
`Method` or `Resources`. There is exactly one H1 with a non-empty intro paragraph; the body is
English and contains no fill placeholders.

`Before you start` states the inputs and access a reader must satisfy first. A skill may check
`python tools/tools.py spec` when it needs a capability; it stops or names the missing capability
instead of creating an area or falling back to another store. There are no optional tools in this
workspace, so every listed tool is present when the checkout passes `check`.

## Resources and links

`Resources` is required whenever `references/`, `scripts/` or `assets/` contain files. It is a
Markdown table:

```markdown
| Resource | Use when |
|---|---|
| `references/chapter.md` | Writing or reviewing a chapter. |
```

Every resource file must appear in that table, and every table row must name a real file. Outside
code examples, every relative Markdown link and resource in `SKILL.md` or a reference file must
stay inside the skill directory and resolve to an existing file; absolute filesystem links are
not portable (HTTP(S) links are allowed). The one exception is the chapter template placeholder
`../../figures/<KNW…>/<stem>.png`: it is accepted as an unfilled template target and must be
replaced with a real package image when the chapter is written. A skill may name workspace paths
as inputs in prose, but it must not require a repository document to be understood or executed.
The research-workflow, text-workflow and figure-workflow skills intentionally cross-reference at the
chapter/evidence/verify seams without linking outside their packages; `research-workflow` hands its
evidence map to the chapter author, not a verification result.

## Loading and scope

A harness that supports Agent Skills discovers the frontmatter, loads the body on demand and
resolves resources relative to the skill directory. There is no workspace loader, central skill
index or generated catalog. Skills explain method; they do not own commands, areas, records,
checks or machine floors. Chapter form, quality bar and review briefs live in
`.agents/skills/text-workflow/references/`; figure design, style, engines and review live in
`.agents/skills/figure-workflow/references/`. They are method assets, not docs pages.

The shipped skills are:

- `research-workflow` — evidence brief, source ledger, evidence map and source quality before
  chapter authoring;
- `text-workflow` — chapter form, quality bar, review briefs and editorial method;
- `figure-workflow` — figure design, style, engines and visual review;
- `search-workflow` — local-library search, verified-first reading and citation method;
- `state-transition-matrix` — a complete event-by-state matrix method;
- `subagent-workflow` — lead/worker delegation, scopes and evidence review.

## Check

`python tools/tools.py check` validates the package contract through
`tools/check/checks/skills.py` (`SKILL-2` to `SKILL-19`). It is static: it does not load a model,
execute a script or judge whether the method works. The checker is the machine floor; this page
is the contract an author reads.
