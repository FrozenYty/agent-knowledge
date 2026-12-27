# 0021 — Explicit startup order drives the generated startup view

- **Status:** Accepted
- **Date:** 2026-12-27
- **Supersedes:** —
- **Superseded by:** —

> Amends the Start-instruction clauses of [ADR 0018](0018-add-a-cached-update-notice.md) and
> [ADR 0019](0019-adopt-a-tool-output-contract.md): the update-notice response rules now live in
> `tools/update/README.md` `## Start`, and `AGENTS.md` starts with the generated startup view.
> Also records the withdrawal of the proposed TOML field-order normalization.
>
> Amended by [ADR 0022](0022-two-phase-lifecycle.md): the single-ordered-view and fixed-Start
> clauses are amended. `startup` remains the pre-work phase and the AGENTS Start boot keeps its
> fixed three steps; the symmetric `finish` view, per-phase metadata and AGENTS Finish step now
> complete the lifecycle. Statements below that `startup` is the only ordered contract or that
> AGENTS has only a Start boot describe v0.10.0 history, not the current two-phase contract.

## Context

This template shares the workspace boot contract. That contract had grown into a long runbook in
`AGENTS.md`: `spec`, baseline `check`, area reads and `update notice`, plus host/area/template
conditionals. Every new startup obligation edited the centre, and the notice response rules lived
in AGENTS rather than in the owning README. Order was implied by list position instead of being
declared by the step's owner.

Two ordering models were considered before the owner chose explicit numbers:

- **dependency-derived checklist.** Declare `after` edges and topologically sort; only a real
  dependency creates precedence. The only candidate edge was `check` before the cache-writing
  `update notice`; `spec` and the other reads are independent. This is minimal, but a checklist
  with no total order makes the safe sequence implicit, and a future dependency would need a new
  relation protocol for little current benefit.
- **canonical tool order.** Reuse the derived display/ownership order (`host, check, figures,
  library, tmp, update`). That order is for maps and menus, not for semantics; a fixed
  check → spec → tool chain would be another arbitrary rule at the centre.

The owner chose an explicit numeric order for predictability and safety: each obligation states
where it sits, the values are auditable, and gaps let a new step insert without renumbering.

Separately, a proposal to normalize TOML field order by role templates, add a reference page and
enforce it with a check was withdrawn. TOML keys are an unordered map; only semantic arrays,
tables and config order carry meaning. `[tools.update]` keeps its owner-locked order
([ADR 0020](0020-bound-update-retries-with-an-invocation-deadline.md)). Editorial field order is
not a contract.

## Decision

1. **Startup is explicit command metadata.** A static `[[commands]]` entry in `tool.toml` may
   declare `startup_order = <positive integer>`. Presence means a startup obligation; there is no
   separate `startup = true` flag. The value is a positive integer and not a boolean, values are
   globally unique, and gaps of 10 are recommended (the same spirit as `base_order`; gaps are not
   enforced).
2. **Declaration constraints.** `startup_order` is allowed only on static `tool.toml` commands;
   dynamic `extra_commands` and `protocol.toml` commands cannot declare it (`STARTUP-1` reports a
   protocol-manifest declaration, and kernel discovery rejects a dynamic one). A startup command
   takes no required params and must not require a session (`requires_session = false`; this
   workspace has no session lifecycle or session-gated commands). Optional params with defaults
   are allowed. `mutates` may be true only for a safe cache-writing startup command (currently
   `update notice`).
3. **Global uniqueness and early failure.** Values are unique across all tool manifests and
   kernel-owned steps, including collisions with the kernel `spec` step at 40. Kernel discovery
   validates every declaration before dispatch; an invalid or colliding declaration fails
   ordinary dispatched commands with exit 2 and names the conflicting owner (`--version` and
   `version` are handled before discovery). `check` rule `STARTUP-1` checks the static declaration
   rules, including kernel-step collisions.
4. **Kernel-owned step.** `spec` has no tool manifest, so the kernel keeps an explicit
   `KERNEL_STARTUP_STEPS` table: `spec` at order 40, summary
   "Show enabled commands for this instance.", owner `tools/README.md#start`.
   `check` is a normal tool root command (`path = []`) declared at order 30 in its manifest. There
   is no fixed chain; every step carries its own number.
5. **Current values.** Knowledge: `check` 30, kernel `spec` 40, `update notice` 50. The workspace
   template uses 10 `state read`, 20 `handbook routes`, 30 `check`, 40 `spec`, 50 `update notice`.
   The values are explicit owner choices and change only by editing the declaring manifest or the
   kernel table; canonical tool order does not imply or reorder them. `library` and `figures`
   have no startup command.
6. **One generated ordered view.** The kernel exposes the read-only root view
   `python tools/tools.py startup`. It takes no arguments, runs no tool command or handler
   (discovery still imports tool modules and calls their `extra_commands(ctx)` where defined),
   and prints the steps in ascending numeric order: the order value, the copyable
   `python tools/tools.py ...` command, the step summary (manifest command summary for tool
   steps; kernel-table summary for `spec`) and the owner pointer
   (`tools/<name>/README.md#start` for tool commands; `tools/README.md#start` for the kernel
   `spec` step). Root `--help` still lists tools only. The `startup` view is the sole ordered
   startup contract.
7. **`spec` is unchanged.** `spec` remains the capability inventory of enabled tools and
   commands: no `spec.startup` array and no `startup_order` field in its command output. The
   manifest is the machine source for declarations; consumers that need the ordered checklist
   read the `startup` view. The capability inventory is not a startup plan.
8. **Owner READMEs and the AGENTS boot.** Every tool declaring a startup command has a
   `## Start` section in its owner README, and every kernel-owned startup step's owner document
   has one; `STARTUP-2` checks both (currently `tools/README.md#start` for the `spec` step).
   `check` and `update` own their `## Start` procedure, and `tools/README.md` owns the kernel
   `spec` step's `## Start`; `tools/update/README.md` takes the update-notice response rules
   (stdout update → tell the owner and ask before inspecting or applying; stderr
   `update: check failed ...` exit 2 → tell the owner the check failed, do not claim up to date,
   continue, never auto-run `update status`; silent 0 → continue). `AGENTS.md` Start is a fixed
   three-step boot: read the page and router; run `python tools/tools.py startup`, read each
   tool step's owner README `## Start` and the kernel `spec` step in `tools/README.md`, then
   carry out the steps in the ascending order shown, reporting a failed step; use skills when a
   task matches. `ROUTE-4` checks a numbered AGENTS Start step contains the literal
   `python tools/tools.py startup` and "ascending order". This template has no handbook route,
   so there is no workspace `ROUTE-3` handbook clause. Host, area-use and template-update
   conditionals live in Work or the owner READMEs.
9. **TOML field order is not normative.** No role-order normalization of manifests is made, no
   `docs/reference/toml.md` or field-order rule is added, and no field-order check exists. Only
   semantic arrays/tables/config order is authoritative: commands, params, states, fields,
   sections, kinds/sources `order`, `[ids.prefixes]`, `[tools.<name>]` order and the locked
   `[tools.update]` field order. New `startup_order` sits near the other command flags where its
   owner reads it best. The knowledge surface's omission of `requires_session` remains a
   documented surface difference, not an ordering rule.
10. **No migration.** There is no new config setting, entry field, journal event, figure rule,
    catalog layout or cache schema, and no data/config/cache migration. An existing checkout
    merges the template-owned files, runs the gates and copies `VERSION` last.

## Rationale

- Explicit values are predictable and safe: baseline validation, enabled surface, advisory notice.
  The full sequence is visible in one generated place and auditable against manifests; gaps of
  10 allow insertion without a renumber sweep.
- Presence-as-membership keeps one declaration. Static-only, no-required-params and no-session
  constraints guarantee a startup command is runnable before work. Validating even disabled
  optional declarations and kernel steps catches collisions before discovery silently changes
  meaning (the workspace has optional tools; this template does not).
- A kernel-owned `spec` entry is honest about ownership: `spec` has no manifest, so the kernel
  table holds it; `check` declares its own order in the check manifest. `startup` being the only
  ordered contract avoids duplicating a sequence in AGENTS prose and in `spec`.
- Owner READMEs own each step's exact procedure and failure behavior; AGENTS keeps only the
  generic failed-step rule. The fixed three-step boot does not grow when a tool gains a startup
  obligation: the tool declares its order and owner README section instead.
- Withdrawing TOML field-order normalization avoids a check that enforces an editorial preference
  with no behavior and no semantic derivation; the owner-locked `[tools.update]` order is a real
  interface choice and stays.

## Consequences

- New startup obligations require a unique `startup_order` and an owner README `## Start`; a
  collision or invalid value makes ordinary dispatched commands fail discovery with exit 2
  until fixed. `STARTUP-1`, `STARTUP-2` and `ROUTE-4` keep the declarations, owners and AGENTS
  boot from drifting.
- `spec` consumers see no new field; root `--help` still lists tools only. A consumer wanting the
  ordered checklist reads `startup`; no structured `spec.startup` exists yet.
- Adding, reordering or disabling a startup step is a manifest edit (or the kernel table for a
  kernel-owned step); canonical tool order, TOML key order and AGENTS do not change.
- The three-step AGENTS boot, owner READMEs, tools README, architecture, concepts, roles, output
  contract, apply guide, README, roadmap and tests README are updated in v0.10.0; no
  entry/journal/figure/catalog/config migration is required from v0.9.0.
- TOML field-order normalization is not delivered: no reordered manifests, no new reference page
  and no `TOML-ORDER` check. Existing `[tools.update]` order remains locked; other key order stays
  local editorial choice.
- Like every boot instruction, `check` validates the declarations and documentation, not whether
  an agent actually ran the steps.

## Revisit when

- A real dependency between startup steps appears that explicit numbers cannot express safely, or
  frequent insertion forces renumbering; then consider a narrow dependency edge and topological
  rule instead of more ordering conventions.
- The startup list grows dense enough that 10-gaps or numeric order stop being self-explanatory.
- A startup command needs required params, a session or a dynamic declaration; change the
  contract deliberately rather than weakening the boot guarantee.
- A structured consumer needs startup order from `spec` or another machine surface; add an
  explicit structured export rather than overloading the capability inventory.
- TOML field-order drift becomes a real maintenance problem; prefer a schema as single source
  over an editorial role-order check.
