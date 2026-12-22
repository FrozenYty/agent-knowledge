# 0012 — verified chapters bind their figure package

- **Status:** Accepted
- **Date:** 2026-12-23
- **Supersedes:** —
- **Superseded by:** —

## Context

[ADR 0009](0009-knowledge-entries-have-a-verified-lifecycle.md) binds `verified` to a canonical body
digest, and [ADR 0010](0010-chapters-follow-a-textbook-form-and-a-quality-gate.md) defines the
quality gate for a chapter. v0.3 makes figures required chapter material: a chapter's claim can
depend as much on a plotted value, a diagram or a geometry as on its prose, yet a body digest does
not notice an edited PNG or generator. If verification covered only the text, a generated figure
could change or disappear after `verify` and the chapter would still call itself verified.

The figure floor also needs a machine home: a chapter that teaches without any generated figure is no
longer acceptable, while a draft must still be allowed to be incomplete. This change must extend ADR
0009's digest scope without rewriting that accepted record or turning figures into records with their
own lifecycle. It must also say what happens to v0.2 entries verified under body-only digests and
with no figure packages.

## Decision

**A figure floor in the chapter contract.** `tools/library/chapter.toml` declares
`[figures] minimum = 1`. Chapter readiness requires at least one Markdown image whose target is
inside the entry's own `../../figures/<ID>/` package (after code is ignored); tables, prose,
external URLs and arbitrary local images do not replace it. An image outside that package is a
readiness finding and a `FIG-4` failure. For a `drafted` entry a missing figure is a note in
`library check` and does not fail the aggregate gate; for a `verified` entry it is a problem;
`library verify` refuses a chapter below the floor. The floor is a count of one; figure quality,
aesthetics and sufficiency beyond the floor are judged by the quality gate, not by the count.

**Chapter material digest.** `library verify` and `library retire` record a chapter material digest
instead of the body digest alone:

- For an entry with no `figures/<ID>/` package (or an empty one), it is exactly the v0.2 canonical
  body digest: the parsed body after frontmatter, CRLF/CR normalized to LF, trailing whitespace
  removed, UTF-8, SHA-256.
- If the package has files, the digest is SHA-256 over a versioned material domain prefix, the body
  digest, then every file in `figures/<ID>/` sorted by relative path, each contributing its relative
  path, a NUL, its bytes and a NUL. PNG, SVG, generator and `.drawio` source are all covered; nothing
  else is.

Frontmatter and `updated_at` remain outside the digest, so `library touch` still does not invalidate
verification. The `digest` column keeps its single `sha256:<64 lowercase hex>` form, so the journal
schema and the protocol's states and events do not change. `library check` compares the recorded
digest with the current chapter material digest, not with the body alone.

**Drift and retirement.** A `verified` entry whose body or figure package no longer matches its
recorded digest is `changed since verified`: after `library index` the catalog marks it and
`library check` reports a note, not a problem, until a new `verify` records the current material. A
`retired` entry whose material no longer matches its recorded `retire` digest is a problem (`JRN-3`):
retirement is a recorded snapshot of the material, so silent change after retirement is not a note.
`figures check` separately owns the package contract (`FIG-1`…`FIG-5`) and chapter reference
ownership; it is static and never a quality verdict.

**Compatibility and migration.** A v0.2 `verified` entry with no figure package keeps its recorded
body-only digest and is not marked as drift merely for having no package. The v0.3 figure floor still
applies: as a `verified` chapter without a generated figure it has a readiness problem, and
`library verify` refuses it. To become clean under v0.3 it adds at least one generated figure to
`figures/<ID>/`, references it with alt text and caption, completes the figure review, and runs
`library verify` again; the new event records a chapter material digest including the package.
Drafted entries simply report the missing figure as a note until then. Entries verified with a
package under v0.3 must be re-verified after any change to a package file.

**Boundary.** This ADR extends ADR 0009's lifecycle and gate rather than superseding them; it amends
only the digest scope and adds the figure floor and drift consequences. It does not rewrite ADR 0009
or ADR 0010 and adds no state, event, journal column, command or second approval. The figure package
contract is [ADR 0011](0011-figures-are-generated-dual-engine-chapter-assets.md); the skill seam is
[ADR 0013](0013-text-and-figure-workflows-are-separate-skills.md).

## Rationale

A verified claim should name the object a reader receives: text plus the figures that carry part of
its argument. Hashing every package file, including generator and source, makes changes to the image
or its means of production visible; hashing only PNG would miss a generator that no longer rebuilds
it. Sorted relative path plus bytes is deterministic, independent of timestamps and platform, and
covers added, removed or renamed files. A versioned domain prefix separates the material digest from
the body-only digest.

One digest covers both body and package because the chapter is one teaching object; separate figure
verification would create a second gate and queue, and a `verified` chapter could be half-verified.
Reusing `verify`/`retire` and the `digest` column adds no protocol surface; drift remains a note until
re-verified, consistent with ADR 0009. Treating a retired material mismatch as a problem mirrors the
existing retired-digest rule and protects the record.

The floor is one, not a quota: a chapter needs a generated figure to be a chapter under v0.3, while
the exact count, roles and density remain quality judgement. Drafts get notes so an unfinished
chapter is still allowed to exist. Body-only compatibility avoids manufactured drift for v0.2
verification and does not pretend it covered figures; the floor makes the next verification include
one. Migration is therefore incremental: add a figure, review, re-verify.

Rejected alternatives: hashing only the body plus a separate figure manifest (a second ledger to keep
in sync); a separate `verified` state for figures (a second lifecycle and approval); per-caption
hashes or attachment records (over-modeled and they miss generator changes); requiring a figure of
every draft (`verify` is the gate; the draft note keeps the aggregate check green); auto-invalidating
v0.2 body-only entries as drift (their recorded gate was for the body and cannot have included
figures that did not exist); a quota such as four to eight figures (a symptom, not a gate).

## Consequences

- `tools/library/chapter.toml` has a `[figures] minimum = 1` table; `CH-2` readiness reports missing
  figures as notes for drafts and problems for verified entries; `library verify` refuses below the
  floor.
- `library verify` and `library retire` write the chapter material digest; `library check` (`JRN-3`)
  compares the recorded digest with the current body plus package; verified drift stays a note after
  catalog refresh, retired material mismatch is a problem.
- Any change to a PNG, SVG, `figures.py` or `.drawio` source invalidates a verified chapter until it
  is re-verified; `library touch` does not affect figure files. Run `figures build` after a
  generator or source change, then `library index` to refresh the catalog so the drift note is
  reported.
- A v0.2 verified entry with no figure package keeps its body-only digest; v0.3 readiness reports its
  missing figure and `library verify` requires a figure and a new chapter material digest. Migration
  is documented in the template-update how-to.
- The journal schema, `knowledge-entry` states and events, and the `verify` note fields are
  unchanged; figure review evidence folds into the existing review note.
- Figure package structure and engine rules remain ADR 0011; the static `figures check` rules and the
  quality review remain separate from this digest binding.

## Revisit when

- a figure's identity or content needs a finer binding than the whole package, for example per-figure
  provenance;
- the digest has to cover material outside `figures/<ID>/` or non-generated attachments;
- the figure floor should change, or a chapter form needs more than one figure count rule;
- a second verification gate for assets is genuinely needed (a new ADR first);
- v0.2 body-only compatibility can be removed after every live verified entry has been re-verified
  under the material digest.
