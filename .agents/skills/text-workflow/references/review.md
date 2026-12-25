# Review and verification

This file defines the two independent review passes, the depth required for each scope of change, the findings form, and the one-line note recorded by `library verify --note`. It works with `quality.md` (the bar), `chapter.md` (the form), and the sibling `figure-workflow` skill's figure form and review brief. Reviews give pass/fail judgments and findings, not scores; what was not checked is part of the record. The author is the only writer throughout.

## Review scopes

Choose the scope honestly before reviewing; it sets the minimum depth. The library tool checks that the verify note is non-empty and carries the required field names; it cannot judge whether the scope is honest. The note and the journal are the record.

| Scope | When it applies | Minimum review |
|---|---|---|
| `new` | A chapter being verified for the first time, or a full rewrite of it. | Verifier and cold reader, both on the whole chapter and every figure. |
| `substantive` | A change to explanations, objectives, scope, examples, exercises or answers, figure data, generators, sources, captions or alt text, tables, or structure that can change what or how the reader learns or what they see. | Verifier and cold reader, both on the changed material, every figure, and everything that depends on it. |
| `targeted` | A bounded correction to named examples, answers, figures, sources, or a short passage that does not change the reader's path. | Verifier re-derives every changed example, answer, figure, and source, opens changed PNGs, and checks the closure it affects. A cold read is required if reader understanding changes; otherwise `cold=not_applicable`, with the reason in the note. |
| `editorial` | A typo, punctuation, formatting, or wording change that does not alter meaning, tasks, answers, claims, sources, or any figure, caption claim, or alt meaning. | `library check` and `figures check` only, with meaning unchanged. No verifier or cold-reader pass; `cold=not_applicable`. |

When a change could alter what a reader learns or must do, treat it as substantive rather than targeted. Any change to an answer, a number, a formula, a definition, a source, figure data, a generator or source file, or a caption's claim is not editorial. If you are unsure between two scopes, use the higher one and record what was reviewed.

## Independence and order

The verifier and cold reader are distinct roles with different failure modes: the verifier catches wrong answers, unsupported claims, and bad data; the cold reader catches missing prerequisites, undefined terms, leaps, and tasks the declared reader cannot do. Neither replaces the other. Both read in fresh contexts that did not write the chapter; the author is not their own verifier or cold reader.

Figure acceptance is not a third pass: the verifier and cold reader perform the figure checks defined in `figure-workflow/references/review.md` as part of these passes, and the author's open-PNG check is preparation, not independent review. There is no separate figure-review state or approval.

Run the verifier first, after mechanical readiness passes. The author resolves blocking findings and rechecks the changed parts; then the cold reader reads the stabilized draft. Fixes after a cold read are rechecked by the role that owns the affected claim: a changed answer returns to the verifier, a changed explanation or task returns to the cold reader. If a fix changes what the reader learns or must do, run a fresh cold read of that part.

Fresh context reduces anchoring but is not proof of truth: it is not statistical independence, and readers from the same model family share blind spots. Independence comes from what the passes do: recompute from the prompt, open the primary sources, run code where the argument is computational, open figures at a readable size and review them against `figure-workflow/references/review.md`, and check units and labels. For a high-stakes or contested chapter, use a different model family when one is available. Record the external basis in the note. An author's rereading is not a verifier pass and not a cold read; if no fresh context is available, leave the entry drafted and report the gap under `not_checked`.

## Verifier brief

You are the verifier. Your question is whether the chapter is correct and supported, not whether it is pleasant to read.

Inputs: the current chapter and the scope of the change. You may read every section, but compute the result before comparing it with §7.

1. Recompute from the prompt, not from the author's answer. For each complete example, fading or transfer example, numbered answer, numeric checkpoint, and figure or table value, derive the result from the question and stated inputs first; then compare with §7 and the text. Flag wrong values, arithmetic errors, inconsistent units, answers that do not respond to the question asked, and steps that cannot be reproduced from what the chapter supplies.
2. Open the load-bearing sources. Check that each exists, is appropriate and public, supports the specific claim it is attached to, and that its locator (section, page, or URL) lands there. Flag fabricated, dead, vague, or mismatched citations. A source you could not open is not checked; if a load-bearing claim depends on it, the verification is incomplete.
3. Review figures using `figure-workflow/references/review.md`: recompute every plotted or encoded value from the prompt and stated inputs, open each PNG at a readable size, and check the single message, claim/caption/alt agreement, data/numbers/units/labels, clipping/overlap, type size, contrast/colour-plus-second-channel, direct labels, placement, and reproducibility. Check tables against their data and the prose. Do not treat `figures check` as a quality judgment. If a figure cannot be opened or recomputed, record it under `not_checked` and do not report it as verified.
4. Check closure where correctness depends on it: an answer that assumes an unstated result, a formula missing its condition, a step whose justification is missing. The cold reader owns the reader's experience; you own whether what is claimed follows.
5. Report findings and `not_checked` using the forms below. Do not rewrite the chapter. Provide the smallest fix that resolves each finding.

A verification pass means: the required re-derivations and source checks were carried out, no blocking finding remains, and `not_checked` states any remaining gap. It does not mean every conceivable error is excluded.

## Cold-reader brief

You are the cold reader. You are the reader declared at the entry: you know only the chapter and the entry knowledge §0 declares. Do not use other entries, author notes, review findings, working notes, or hidden context. Use §7 only after attempting the tasks.

1. Read the opener and §0 first. Check that you are the declared reader, that the prerequisites are what you have, and that the objectives and scope are clear. Note anything you would need before starting.
2. Read §1–§6 in order as a reader. At each checkpoint, write your answer before moving on. Try the hidden step of a fading or transfer example before you continue. If you must look up something the chapter did not declare or supply, stop and record the stall.
3. Attempt every exercise in §6 before reading §7, including the transfer item. Mark each as answered confidently, guessed, stalled, or not attemptable.
4. Now read §7. Compare your answers. Record differences, answers whose key step you could not derive from the chapter, and common wrong turns that would not help a reader who made the mistake.
5. Revisit each figure and table as a reader, using the figure checks in `figure-workflow/references/review.md`: say what the figure shows in your own words, why it is there, and how it supports the neighboring claim. Compare its caption and alt text with the rendered PNG. Record anything unlabeled, unexplained, unreadable, misleading, inconsistent with the prose, or missing a clear takeaway.

Report each stall or closure gap as a finding: location, severity, evidence (your attempted answer, the sentence where you stopped, or the missing link), and the smallest fix. Also report what you could not test under `not_checked`. Do not rewrite or edit the chapter; report only. Judge whether the chapter gives the declared reader enough to learn and to complete the tasks; leave claim and source correctness to the verifier.

A cold-read pass means: you attempted the required tasks from the declared entry, no blocking closure or comprehension finding remains, and `not_checked` states any remaining gap. Name what you completed.

## Findings form

Report findings in a small, stable block. Give each a local identifier, a location, a severity, the evidence, and the minimal fix.

- **F1 — blocking — §3, Example 2, step 3.** The step adds 7 to 12 and prints 20. Evidence: recomputed from the stated inputs as 19; the printed total is 20, and the following check repeats 20. Minimal fix: change both occurrences to 19.
- **F2 — non-blocking — §2.2, micro example.** ... Evidence: ... Minimal fix: ...

Fields:

- **Location:** section, heading, label, answer number, or line, stable enough for the author to find it (`§3, Example 2, step 3`; `§7, answer 4`; checkpoint `C2`).
- **Severity:** `blocking` or `non-blocking`. Blocking means a wrong answer or claim, an unsupported load-bearing claim, a missing answer or source locator, an undefined required term, a missing prerequisite, an unexplained essential figure, a task the declared reader cannot do, a leftover placeholder, or a mismatch the reader would act on. Non-blocking means optional clarity, polish, or enrichment that does not prevent learning or falsify the chapter. Severity is about whether the finding blocks a pass, not a score.
- **Evidence:** the recomputation, the source passage and locator, the rendered observation, or the cold reader's attempted answer or stall. "It feels unclear" is not evidence; quote or point to what stalled.
- **Minimal fix:** the smallest change that resolves the finding. Do not rewrite the chapter in the review.

No finding quota applies: report every gap that affects the reader or the truth, and no padding. A finding identifier is local to its review, not a record identifier. Figure findings use the same fields and the figure-specific severity criteria and evidence in `figure-workflow/references/review.md`; wrong figure data, missing units, a clipped or unreadable key label, colour-only encoding, or a claim/caption/alt mismatch is blocking.

## Verification note

`library verify <ID> --note "..."` records the pass. The note is one line; tabs and newlines are not allowed, and `;` separates the fields. The tool requires the fields `scope`, `verification`, `cold`, `findings`, and `not_checked` to be present and the note non-empty. It does not check whether their values are true. Record `evidence` whenever the review relied on external computation, opened sources, or rendered figures; keeping it in the standard form below lets a later reader see what the pass rests on.

Figure review evidence belongs in this same note; there is no separate figure-review record or state. The verified record also binds the **figure package digest** together with the canonical body digest: `library verify` hashes the body and every file in `vault/figures/<ID>/` (PNG, SVG, generator, and optional `.drawio` source). Any figure export, generator or source change makes a verified chapter `changed since verified` after the catalog is refreshed, until a new `verify`; `library touch` does not alter figure files. After any such change, rebuild, repeat the figure review, and verify again. Put the figure review basis (PNGs opened, data recomputed, stems reviewed, build/check results, or a review note pointer) in `evidence`, and its findings and gaps in the fields below.

The standard form, in this order:

```text
scope=...; verification=...; cold=...; findings=...; not_checked=...; evidence=...
```

| Field | What to write |
|---|---|
| `scope` | One of `new`, `substantive`, `targeted`, `editorial`, with the change reviewed. Example: `scope=targeted (fixed exercise 3 and answer 3)`. |
| `verification` | Result and what was independently re-derived or opened. Example: `verification=pass, examples 1-2, checkpoints C1-C4, exercises 1-5 and both figures recomputed from the stated inputs, all cited locators opened, PNGs opened at full size`. For `editorial`: `verification=check-only, meaning unchanged`. For `targeted`: name what was rechecked. |
| `cold` | Cold-reader result and what was attempted. Example: `cold=pass, declared entry, all tasks attempted before §7, each figure explained in own words, two stalls fixed and rechecked`. Use `cold=not_applicable` only for `editorial`, or for `targeted` with no reader-facing change, and give the reason. |
| `findings` | Disposition of findings, for example `findings=none open (2 blocking fixed and rechecked, 1 non-blocking recorded)` or `findings=none`. Do not write none while a blocking finding is open. |
| `not_checked` | What was not checked and why, or `none`. Name unavailable sources, unrendered figures, or sections outside the scope. |
| `evidence` | Where the independent check lives or what it rests on: a recomputation note, a source locator, a rendered figure, a figure-review result, a scratch path, a commit or diff pointer. Point at the figure review whenever figures were checked. Optional when already clear from `verification`; `evidence=none` if nothing beyond the chapter and its cited sources. |

A filled example for a new chapter:

```text
scope=new; verification=pass, examples 1-2, checkpoints C1-C4, exercises 1-5 and both figures recomputed from the stated inputs, all cited locators opened, PNGs opened at full size; cold=pass, declared entry, all tasks attempted before §7, each figure explained in own words, two stalls fixed and rechecked; findings=none open (3 blocking fixed, 1 non-blocking recorded); not_checked=one secondary source behind a paywall not opened; evidence=recomputation notes in the review scratch, both figures reviewed at full size, figures check 0
```

Keep the field order; do not put `;` inside a value. A note records what the reviewers actually did: do not write `verification=pass` without a pass, do not invent scope, and do not hide an open finding. For `editorial`, use `cold=not_applicable` and `verification=check-only ...`; for `targeted` without a reader-facing change, say why under `cold`. New and substantive work without a cold read is not verified. The tool accepts the note when its fields are present; only the reviewers' honesty makes it evidence.
