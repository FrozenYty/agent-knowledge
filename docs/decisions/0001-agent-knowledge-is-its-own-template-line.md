# 0001 — agent-knowledge is its own template line

- **Status:** Accepted
- **Date:** 2026-12-18
- **Supersedes:** —
- **Superseded by:** —

## Context

agent-knowledge borrows conventions from agent-workspace: owned areas, generated views, IDs,
time, checks and update snapshots. It could have been a fork or a specialization of that
workspace, tracking its releases as an upstream.

## Decision

agent-knowledge is an independent template with its own git history, `VERSION`, annotated
release tags and update source. agent-workspace is an inspirational sibling, not a branch and
not an update upstream. `update` compares the local `VERSION` with agent-knowledge releases.

## Rationale

The durable fact here is a knowledge library, not a workbench with work state. Keeping a base
template relationship would make two version truths, two merge ownership systems and a large set
of work protocols part of every knowledge checkout. The family relationship is conceptual and
visible in the docs; it is not a git or release dependency.

## Consequences

- `[tools.update].source` points at the agent-knowledge repository.
- The repository starts with its own `v0.1.0` line; agent-workspace versions are irrelevant here.
- Shared ideas and any MIT-licensed implementation shape are credited, but the history is fresh.
- Template/instance ownership is defined for knowledge paths, not for state or optional areas.

## Revisit when

- the family wants a single distribution channel with a shared runtime package;
- agent-workspace produces security or data-format fixes that cannot be absorbed at the next
  agent-knowledge release without a second update channel.
