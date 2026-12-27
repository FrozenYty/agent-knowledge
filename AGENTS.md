# Knowledge workspace contract

This repository is a checkout-run knowledge library, not a Python package or a service. The
artifact beats every description of it, including this page, and **done means a check that can
fail**, never a feeling.

## Start

1. Read `README.md`, this page, the [docs router](docs/README.md) and the
   [system map](docs/reference/architecture.md); [concepts](docs/reference/concepts.md) is the
   one-page vocabulary map and the [quality model](docs/explanation/quality-model.md) explains
   the gate.
2. Run `python tools/tools.py spec` to see the commands enabled in this checkout. Run
   `python tools/tools.py check` before you change anything, so a pre-existing failure is not
   attributed to your work.
3. Before using an area, read its owning tool's README and current view: [library](tools/library/README.md)
   owns `vault/library/` — entries, journal and generated catalog; [figures](tools/figures/README.md)
   owns `vault/figures/` — one generated package per live entry. The area table below maps owners to
   locations; [roles](docs/reference/roles.md) owns the class and update-ownership rules. The
   reader-facing Obsidian vault is the `vault/` directory; the repository root is the agent
   workbench, not a vault.
4. Use `.agents/skills/` when a task matches a method. A skill is a self-contained method package;
   it owns no area, enables no tool and never invents a record type. Start from the method that
   matches the work and follow its `Before you start`.
5. Before changing tools or tests, read `tools/README.md`, `tools/check/README.md` and the owning
   tool README. Before changing docs or a skill, follow the [docs router](docs/README.md) rules and
   the [skill package contract](docs/reference/skills.md).
6. For a template update, `python tools/tools.py update status` is an explicit read-only network
   query, not part of `check`. `update download` writes only `tmp/cache/update/`; merging is
   Agent-owned and `VERSION` changes last. Follow
   [apply a template update](docs/how-to/apply-template-update.md).
7. Run `python tools/tools.py update notice` once at Start. It is a cached reminder that
   writes only `tmp/cache/update/notice.toml` and never affects `check`. If it prints an update
   line on stdout, tell the owner and ask whether to inspect or apply it; do not download or
   merge without the owner's decision. If it prints `update: check failed ...` on stderr and
   exits 2, tell the owner that the update check failed; do not report the checkout as up to
   date, and continue the task. Do not run `update status` automatically; the owner can ask for
   details.

## Work

- The **library is the durable truth**: authored entries live in `vault/library/entries/`, the
  append-only editorial journal in `vault/library/journal/`, generated views in `vault/library/catalog/`;
  figure packages live in `vault/figures/`. Read the catalog, the journal fold and the current view
  before changing or relying on a record.
- Follow the [tool output contract](docs/reference/output-contract.md): stdout is the answer,
  stderr is why there is no answer; exit 1 is a negative verdict, exit 2 means the command could
  not produce a result and exit 3 is a refusal. A `library search` miss prints `library search:
  no matches` on stdout and exits 0; invalid library data is findings plus a summary on stdout
  with exit 1. Report version surfaces with the `v`-prefixed release tag (`knowledge v0.9.0`).
  When you change CLI output, update its exact-output test and owner README/example in the same
  change.
- **Find before writing or answering.** `python tools/tools.py library search <terms...>` is a
  read-only candidate scan, not an answer or proof of coverage. Follow the
  [search-workflow](.agents/skills/search-workflow/SKILL.md): prefer verified material, read full
  sections, cite `KNW… §`, and state conflicts and gaps. Never present a draft as verified.
- **Research before drafting.** For a new chapter or a substantive change, follow the
  [research-workflow](.agents/skills/research-workflow/SKILL.md): frame the brief from the reader,
  objectives and scope; open authoritative sources; keep a source ledger and evidence map in
  scratch; and hand gaps, conflicts and limits to chapter authoring before prose is written.
  Research owns no library record and does not replace independent verification.
- **Change records through their owning commands.** `library new` allocates the ID; `library
  touch` records content freshness; `library verify` records the quality gate; `revise`, `retire`
  and `restore` move editorial state; `library index` regenerates the catalog (required after a
  figure build or a direct edit); `figures new`, `build` and `check` own figure packages. Never
  hand-write an ID or timestamp, rename an entry file, hand-edit the journal or catalog, or delete
  an entry or figure package. Fields, the chapter form, the quality gate and the figure contract
  belong to `tools/library/README.md`, `tools/figures/README.md` and the chapter method skills
  (`research-workflow`, `text-workflow`, `figure-workflow`).
- **An entry is a complete textbook chapter**, not a summary or a Q&A card. Editorial state is the
  journal fold, not a field; `verified` means the chapter material at its recorded digest passed
  the quality gate: not truth and not owner acceptance. Every verified chapter must have at least
  one generated figure — a draft missing one is a readiness note — and `library verify` binds the
  body and its figure package together.
- Put each artifact in the area that owns it (see the table below and
  [roles](docs/reference/roles.md)). Before creating a file, name its owner and deterministic
  location. A temporary probe is still a file: create a `tmp/scratch` entry through
  `python tools/tools.py tmp scratch new`, or use the system temporary directory when it must not
  enter the workspace; never write directly into `tmp/` or the repository root.
- A generated view is read, not edited. Run the owning command. One writer per generated file or
  shared scope; if you cannot separate two writes, sequence them.
- Use the host's clock and file ports through the owning commands; never hand-write timestamps or
  IDs or replace workspace files directly. Run checks through the owning tools.
- Tools and checks receive one root-bound `ctx`: read workspace/vault paths from `ctx.root`, host
  services from `ctx.host` and configuration from `ctx.config` at call time. Never add
  module-level root, vault, host, config or record-cache globals; use `ctx.now_stamp()`,
  `ctx.now_utc()`, `ctx.new_id(...)` and `ctx.host.fs`. `Path(__file__)` locates code and
  code-owned assets only. Code may be cached by content; data is always read fresh. A figure
  generator inside `vault/figures/<ID>/` owns its own `HERE`; it is content, not tool runtime.
- Commit only when the request calls for it. Run `check` again after the final change; run pytest
  when behavior changed.

## Where a thing goes

| Area | Holds | Owner | Class |
|---|---|---|---|
| `vault/figures/` | one flat generated package `<KNW…>/` per live entry | figures | instance-owned |
| `vault/library/entries/` | authored knowledge entries: flat, one `KNW…` file per entry | library | instance-owned |
| `vault/library/journal/` | append-only editorial events; editorial state is its fold | library | instance-owned |
| `vault/library/catalog/` | generated views: index, contents, topics and terms | library | generated |
| `tmp/` | `scratch/` entries via `tmp scratch new` and `cache/<tool>/`; never a deliverable | tmp | disposable |
| `.agents/skills/` | self-contained method packages; not tools or areas | template | template-owned |
| `docs/` | explanation, reference, how-to, decisions and roadmap | template | template-owned |
| `tools/` | programs, source only | template | template-owned |
| `tests/` | behavior suite | template | template-owned |

Do not invent an area for something that belongs in one of these, and do not add `.gitkeep`.
`vault/library/entries/`, `vault/library/journal/` and `vault/figures/` may be absent in a pristine instance; absence
means empty, and the owning command creates them. **`vault/` is the real content directory that
Obsidian opens**: the owning tools write it directly, so it is neither a projection nor a copy;
reading has no export or rebuild step. Local app state under `vault/.obsidian/` and `vault/.trash/` is
ignored and is not part of the repository. The repository root is authored-only
(`README.md`, `AGENTS.md`, `VERSION`, `config.toml`, `LICENSE`, `.gitattributes`, `pytest.ini`,
and the authored content directory `vault/`): no stray cache, probe, log or generated view belongs
there. `config.toml`, entries, journal and figure packages are instance-owned; the catalog is
generated. Tool-owned rows follow canonical tool order; the other authored rows are
template-owned. The ownership table and merge rules live in
[roles](docs/reference/roles.md) and
[apply a template update](docs/how-to/apply-template-update.md).

## Boundaries

- No Python package, console script or `pyproject.toml`; specialization edits the checkout, not a
  distribution.
- No generic state tool or state engine, no task, handoff or succession protocols and no session
  registry. `library` owns one fixed `knowledge-entry` protocol; editorial state is the journal
  fold, and git and the journal are the history.
- No owner acceptance, `submitted` state or review queue; no status or other extra field in an
  entry; no revision packets, tokens or mutable ledger. No scores, levels, finding quotas or
  scoring rubric. `verified` is a recorded quality gate, not truth.
- No delete or purge command: never delete an entry, a journal row or a figure package; `retire`
  and `restore` keep history.
- No figure editorial lifecycle, approval queue, figure catalog, screenshot import or attachment
  store. A figure is generated chapter material bound to the chapter's `library verify`;
  `figures check` proves the artifact contract, and visual quality is judged in `figure-workflow`.
- No search index, embedding store, RAG service, query log, saved search, answer store or search
  state. `library search` is a read-only lexical scan of existing entries; it adds no tool, area,
  config key, prefix, catalog view, protocol or STM.
- No optional tools, no hand-maintained corpus index and no second skill loader or catalog. The
  directory, owner READMEs, generated catalog and docs router are the discovery surface; a harness
  discovers `.agents/skills/`, and `check` validates its package contract.
- No Obsidian plugin, MCP server, projection vault, export copy or sync service is required to
  read the library. `vault/` holds the authored Markdown, generated figures and catalog directly;
  Obsidian opens that directory and refreshes external edits. `vault/.obsidian/` is local reader state,
  not a deliverable, a second source of truth or a place for secrets.
- No hard-coded machine path in template code, docs or a figure package. The draw.io CLI location
  belongs in the instance `config.toml` (`[tools.figures].drawio`), `DRAWIO_EXE` or `PATH`.
- English is the language of code, docs, frontmatter keys, generated scaffolding and skills.
  Knowledge entry bodies are the reader's language (Chinese, with English technical terms where
  they are the concept); stored content is standard Markdown, not Obsidian-only syntax.
- Do not add a remote, write secrets, or commit and push without the owner's request.

## Finish

Always run:

```text
python tools/tools.py check
```

When code or tests changed, also run the affected targets or the full parallel suite:

```text
python -B -m pytest -q -n 8
```

The full suite is required for shared runtime/harness changes (`tools/kernel.py`, `tools/lib.py`,
`tools/host/`, `tests/support.py`, `tests/conftest.py`, `pytest.ini`), local code/test conflicts
or edits, and before a release. For a clean template update with only docs or vault data changed,
`check` plus the affected owner checks/targeted tests are enough; CI always runs the full suite
and coverage. See [tests/README.md](tests/README.md).

`check` is the structural gate over the current tree; `library check` also prints readiness notes
for drafts and `changed since verified` notes. `figures check` runs inside `check`; `figures build`
is a separate local step that needs matplotlib/numpy and, for `.drawio`, the draw.io CLI. Before
reporting, run `git status --short`: untracked entries at the repository root are stray. A red
`check` is not done: fix the problems you introduced, including probe files and leftover
temporary directories; if a problem remains, name its path and cause. Report in three parts: what
changed, how it was verified, and what is left.

A library answer is finished when `search-workflow`'s conditions hold. Design reasons live in
[docs/explanation/philosophy.md](docs/explanation/philosophy.md),
[tool-design.md](docs/explanation/tool-design.md) and
[quality-model.md](docs/explanation/quality-model.md); the tool boundary is
[tools/README.md](tools/README.md); the output interface is the
[tool output contract](docs/reference/output-contract.md); each owner README owns its commands
and refusals.
