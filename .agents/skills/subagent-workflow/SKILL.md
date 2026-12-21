---
name: subagent-workflow
description: "Use when delegating independent work to subagents — write exact briefs and acceptance checks, keep write scopes disjoint, review worker evidence, and integrate as lead."
---

# Subagent workflow

A subagent gives a second context, not a second owner. This method starts after the lead has chosen
to delegate. It makes the delegation reviewable, keeps rework local, and leaves one lead accountable
for the final result. This is a generic basic skill: it owns no area, creates no record and enables
no tool. A knowledge task still uses the owning skill and contract for its acceptance.

## When to use

- The lead has already chosen to use two or more subagents or parallel workers.
- The work can be separated into artifacts with disjoint write scopes.
- Each piece has an exact output and an acceptance check the lead can re-run.
- A fresh context is cheaper than carrying the whole conversation into every piece.

## When not to use

- The question is only whether to parallelize. That is a planning decision, not this method.
- No subagent capability exists.
- Two pieces need the same file or shared mutable state.
- The work is too small for the coordination and review cost.
- Acceptance cannot be stated, so no worker result can be reviewed.

## Before you start

- Name one lead. The lead owns review, rework, integration, the final check and any commit the
  owner has requested.
- Freeze the requirements the user has already stated. Do not reopen them during execution.
- Define the final artifact and an exact acceptance check for every task: a command, a byte
  comparison or a literal result. A prose summary is not acceptance. A read-only review's artifact
  is its report, and its acceptance is the required coverage and evidence, not an edited file.
- Give every task exactly one writer and a disjoint write scope. A read-only reviewer has no write
  scope in the library or source tree; its findings belong in its result or a disposable scratch
  report, never in the reviewed document.
- State the lead's decision authority and the escalation boundary before launch.
- Cap the number of concurrent workers at what the lead can actually review.
- Agree the review rounds and the stop rule before launch.

## Method

1. Freeze the delegation contract: goal, inputs, non-goals, already-agreed requirements,
   constraints, final artifacts and acceptance. The contract is the user's decision, not a draft to
   renegotiate.
2. Write one self-contained brief per task: goal, input, write scope or read-only scope, output,
   acceptance, dependencies and authority. A worker must not need the lead's hidden conversation to
   execute it.
3. Define the review before launching: who reviews, how findings are stated, how many rework rounds
   are allowed, and which decisions belong to the lead or the user.
4. Launch independent tasks in parallel. While they run, the lead works only on non-overlapping
   preparation or verification.
5. Collect evidence from each worker: artifact, diff, self-test result and stated risks. A summary
   is not evidence.
6. Review the real tree against the frozen brief and acceptance. A finding names the file, line,
   severity and the smallest expected correction. Assume the work is wrong until the check passes.
7. Rework locally. A missed agreed requirement, a worker error or a reversible implementation
   choice is the lead's to fix, reassign or sequence. Ask the user only when the requirement is
   contradictory or genuinely ambiguous, the decision changes scope, acceptance, priority or cost,
   the choice is irreversible or unusually expensive, or the user holds a value judgment the
   contract does not contain. Never ask the user to repeat an agreed requirement, choose a
   reversible detail, or authorize a rework the lead already owns. An escalation is one decision
   request with options and the blocked work; a status report is not a question.
8. Re-run the acceptance check after every rework. Stop after the agreed rounds; if the work is
   still wrong, the lead fixes the last mile and says so.
9. Integrate the accepted artifacts, resolve overlaps, run the final check, and commit as the lead
   when the owner has requested a commit or the release procedure calls for one. No worker owns or
   commits the final diff.
10. Stop every worker and leave no background worker behind. This knowledge workspace has no task,
   handoff or session-state protocol for delegation; do not invent one. Record what was reworked or
   escalated in the final report or the owning review note.

## Done when

- Every task has its exact artifact and a passing acceptance result.
- No two workers wrote the same scope and no worker is still running.
- Every review finding is closed, or explicitly escalated with a decision request.
- The lead re-ran the final check on the real tree and it passes.
- The lead reviewed and integrated the final diff, and committed it when the owner or release
  procedure required a commit.
- No requirement already agreed with the user was reopened.
- The delegation created no unowned record, tool, area or state protocol.

## Failure modes

- The brief is ambiguous and the lead asks the user to define basic work.
- Two tasks share a write scope and one worker overwrites the other.
- A worker returns a green self-test while the real tree fails.
- The lead forwards a contract miss to the user instead of reworking it.
- The lead reopens a requirement the user already fixed.
- A rework loop runs without a stop rule.
- A worker expands its scope and the lead integrates the extra work.
- The lead edits a worker's scope while the worker is running.
- A worker commits the final diff, or the lead skips the final check.
- The lead reports findings without assigning or performing the rework.
- A reviewer edits the chapter it is meant to review, or a delegation creates a task/handoff record
  where the workspace has none.
- A lead runs delegated workers without a stop rule and leaves one running after integration.

## Example

A lead assigns two workers disjoint chapter files and a third fresh-context verifier to recompute
the answers from the prompts. Each writer edits only its assigned file; the verifier only reports
findings. The lead reviews the evidence, has one writer fix its finding, re-runs the acceptance
check, and integrates the result. The lead commits only if the owner or release procedure asked
for a commit. The user is not asked to choose the heading or authorize the rework.
