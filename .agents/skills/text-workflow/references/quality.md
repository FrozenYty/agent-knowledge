# Quality bar

A chapter is judged against the reader, prior knowledge, and learning objectives it declares at its entry. Quality means that this reader can learn from the chapter: the claims are true and supported, and the route to each objective is closed. Apply this bar as pass/fail with findings, not as a score, a set of levels, or a sum of points. Authors, verifiers, and cold readers all judge against it; the mechanical check is only its floor. The form is in `chapter.md`; the review passes and note format are in `review.md`. Figure-specific acceptance uses the sibling `figure-workflow` skill's form, style, engine and review references; the chapter bar still owns whether each figure belongs to the reader's route.

## Minimal closure

Minimal closure is relative to the declared entry: the reader, the entry knowledge listed in §0, and the learning objectives in the opener.

> A chapter is minimally closed when a reader who has only the chapter and the entry knowledge declared in §0 can reach every learning objective, complete every checkpoint and exercise, and follow every worked example; every required term, symbol, assumption, step, example, and answer is available before it is first needed; and no required part exists without a job for the stated reader or objectives.

Closure is not "teach all prerequisites from zero", "cover the discipline", or "reach a length". §0 may declare prior knowledge as an entry; anything the chapter needs beyond that must be supplied or explicitly pointed to before use. Closure is also not correctness: a closed chapter can still be wrong, and a correct chapter can fail to close. Test closure from the declared entry, not from what an expert already knows.

## Closure checklist

Judge each item pass or fail and cite the section or label that supports the judgment. A fail is a finding. The eight items are the operational form of minimal closure; do not average them or trade one against another.

1. **Entry clear.** The reader, prior knowledge, learning objectives, and scope/non-coverage are declared at entry (§0 and the opener). The objectives are 3–5 observable outcomes, and the declared scope matches what the chapter teaches and asks.
2. **Terms and symbols closed.** Every term and symbol the declared reader needs is defined before first use. §8 covers the non-universal notation actually used. No undefined notation survives.
3. **Argument closed.** Every key step carries its reason, assumption, or condition. There is no "obviously", unexplained leap, circular appeal, or hidden premise.
4. **Examples closed.** A complete example has a reasoned route from prompt or input through setup to an answer check. A fading or transfer example has its ending resolved in §7. Micro examples sit beside the concept they fix. Numbers, units, and labels agree.
5. **Practice and answers closed.** Each objective has practice. Every checkpoint, exercise, fading ending, and any pretest target has an answer in §7. Answers give the key step and common wrong turn. Labels close and numbering matches.
6. **Figures and tables closed.** Every chapter has at least one generated figure that carries a claim; tables are supplementary and never substitute for that floor. Each figure or table has a clear job, is placed where it is used, is explained in prose, has non-empty alt text and a caption that states its claim or role, and agrees with the text. Figure quality — one message, claim/caption/alt agreement, data and labels, legibility, style, and reproducibility — is accepted with `figure-workflow/references/review.md`; tables remain under this chapter bar.
7. **Sources closed.** Every load-bearing claim has a public, authoritative source with a usable locator, inline-linked where the claim is made. Each source supports what it is cited for. Nothing is fabricated.
8. **Minimality and boundary closed.** No required content exists only to fill the form; every required part has a job for an objective, prerequisite, or verification. §5 ends with the limits, failure conditions, what the chapter does not establish, and the next step.

## Quality dimensions

Use the seven dimensions to organize findings and the pass/fail judgment. Each is judged pass or fail with evidence; none is scored, weighted, or assigned a level. The dimensions overlap the closure checklist on purpose: closure says what must hold for this reader, and the dimensions say where to look.

| Dimension | Pass when | Typical failure |
|---|---|---|
| **Reader contract and closure** | The declared reader, prior knowledge, objectives, and scope agree with what is taught and assessed; the eight closure items pass from the declared entry; a cold reader can follow the chapter. | An undeclared prerequisite, an objective never taught or assessed, or required tasks that need content outside the declared scope. |
| **Correctness** | Claims, worked examples, answers, checkpoints, numbers, units, and figure data hold up to independent re-derivation and source checks; no answer contradicts its question. | A wrong value or unit, an arithmetic slip, an answer that does not follow its prompt, an unsupported claim, or a fabricated locator. |
| **Explanation quality** | A concrete problem, figure, or case comes before formal definitions; each idea has a definition or claim, an instance, a reason to care, and a checkpoint where it helps; steps carry reasons and conditions; terms arrive before use. | A pile of definitions with no motivating case, "obviously" in place of reasoning, or a missing bridge from intuition to formalism. |
| **Examples, practice, and feedback** | Complete examples are reasoned and checked; a fading or transfer example ends in §7; micro examples sit beside their concept; practice is tiered and mapped to objectives; answers explain key steps and common wrong turns. | A worked example that shows only the answer, an exercise that cannot be answered from the chapter, an answer that gives only a final number, or practice that covers only recall. |
| **Figures and tables** | Every chapter has at least one generated figure that carries a claim; each figure or table has one job, sits beside the prose that uses it, is explained, is readable with non-empty alt text and a caption that states its claim or role, and matches the text; every figure passes the figure quality review in `figure-workflow/references/review.md`. | No generated figure (or only a decorative placeholder), an ornamental or unexplained figure, a figure dump away from its use, missing alt text, a clipped or unreadable figure, or labels, numbers and caption that disagree with the prose. |
| **Sources, scope, and limits** | Load-bearing claims have public, precise, inline-linked sources; §0 states scope and non-coverage; §5 states where the claim or method holds, when it fails, what it does not establish, and the next step. | A reading-list citation with no support claim, a dead or vague locator, overclaiming beyond the sources, or limits omitted or contradicted. |
| **Consistency and portability** | Notation and terms agree across the prose, §7, and §8; headings, labels, and numbering close; the text uses standard Markdown/GFM and LaTeX, with no placeholders or Obsidian-only syntax; internal references resolve. | The same symbol means two things, a number goes stale after an edit, a TODO or TBD is left in, an answer label is missing, or a local link or wiki link is broken. |

## Verdict and findings

- Mark each closure item and each dimension pass or fail with its evidence location. A fail must name what is wrong and where.
- Report each problem as a finding using the form in `review.md`: location, severity, evidence, minimal fix. Severity is blocking or non-blocking, not a score.
- A chapter passes only when every closure item and every dimension passes and no blocking finding remains open. A single fail is not averaged away.
- Findings have no quota: report every gap that hinders the declared reader or weakens a claim, and no padding notes. One real defect is enough to fail; several minor wording notes do not fail a chapter.
- Non-blocking findings may remain open at verify if the note records them. Blocking findings must be fixed, and the changed parts rechecked, before verify.
- Missing evidence is not a pass. If something required could not be checked, mark it fail or record it under `not_checked`; do not call it pass in silence.

## No quotas

The chapter form requires sections and functions, not quantities of content. There are no quotas for H3 headings, tables, checkpoints, exercises, or length. Figures have one floor, not a quota: every chapter has at least one generated figure that carries a claim (`tools/library/chapter.toml` `[figures] minimum = 1`); beyond that floor a figure exists because a claim needs it, never to reach a count. The opener's 3–5 learning objectives and 2–5 readiness questions, and the default three-sentence summary in §5, describe the form's normal expression; they are not a score and not a reason to pad. More figures or more checkpoints do not make a chapter better. Required sections must still be non-empty and do their job, and every exercise must have an answer.

## The mechanical check is a floor

`library check` and the readiness gate before `library verify` enforce `tools/library/chapter.toml` plus the fixed readiness checks in `library_chapter.py`: the fixed opener labels, the required §0–§9 headings in order, non-empty sections, matched checkpoint/answer and exercise/answer numbers, forbidden placeholders, local links, image alt and italic-caption rules, own-package `<stem>.png` image targets, and the `[figures] minimum = 1` floor. Drafts may show readiness gaps as notes; verified entries must have none. The floor counts only Markdown image targets under `../../figures/`; it does not establish that the image is generated, sits in this entry's own package, carries a claim, or is any good. `figures check` verifies the figure artifact contract, while figure quality and its review are owned by `figure-workflow`. Passing these floors means the chapter is structurally fit to review. It does not mean the claims are true, the answers correct, the explanation clear, the examples relevant, the sources supportive, or the reader able to learn. Do not run `library verify` because `library check` passed; the quality bar and the review passes come first.

## What verified means

`verified` is the state recorded by a `library verify` event: for that moment, the current chapter material digest — the canonical body plus every file in the chapter's `vault/figures/<ID>/` package — passed this bar and the review note records the scope, verification, cold read, findings, what was not checked, and any evidence. The state is bound to that digest.

It is not a truth certificate, not owner acceptance, and not a permanent guarantee. A later body edit, or any change to a PNG, SVG, generator, or `.drawio` source in the figure package, changes the digest and leaves the entry `changed since verified` after `library index` refreshes the catalog, until a new verify. `library touch` changes only the timestamp and does not reset figure drift. `library revise` reopens a verified entry as `drafted`; `library restore` returns a retired entry to `drafted` without its old verification. Sources can change, and later reviewers can find what earlier ones missed; respond by revising or retiring and verifying again, not by treating the label as proof.

The earlier library also marked chapters verified, and later review still found errors in them. A verified label did not make those answers correct. That is why this bar separates the mechanical floor, independent re-derivation, the cold read, and a digest-bound quality event, and why `verified` never means true. A quality-gate pass is evidence about a specific text and a specific review, not a verdict about all future readers.

## Applying the bar

- **Author.** Before requesting review, mark the eight closure items pass or fail with locations, open every produced PNG and run the author's figure check in `figure-workflow/references/review.md`, and fix every fail. A self-check is preparation, not an independent pass.
- **Verifier.** Judge correctness, sources, figures, and the closure items that can be re-derived; use `figure-workflow/references/review.md` to recompute figure data and open PNGs; report findings and `not_checked` per `review.md`. The verifier does not rewrite.
- **Cold reader.** Judge entry, comprehension, task completion, and answer usefulness from the declared entry; report stalls and closure gaps per `review.md`, including figure comprehension as described in `figure-workflow/references/review.md`. The cold reader does not rewrite.
- **Author again.** Fix findings, recheck what changed, and request verification only when the bar is met. A pass with recorded non-blocking findings is allowed; a pass with missing answers, wrong claims, or open blocking findings is not.
