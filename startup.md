# Startup — State Recovery After Clear

After a `/clear` or new session, perform these steps before doing any work.

## 1. Read project context

- Read `CLAUDE.md` for architecture, constraints, and tech stack.
- Read `docs/telegram_rpg_game_phased_release_plan.md` for the active plan, phase statuses, and task states.

## 2. Determine current phase

Scan the plan's task tables. Find the first phase that has any row not marked Completed. That is the active phase. Note:
- Which rows are Open (not started yet).
- Which rows are Started (in progress — resume these first).
- Which rows are Blocked (do not unblock without user approval).
- Whether the phase has a written Phase Summary (if yes, the phase is done and the next one is active).

## 3. Check working state

- Run `git status` to see uncommitted changes and current branch.
- Run `git log --oneline -5` to see recent commits and whether the last phase was committed.
- Check if any source files exist yet (`ls src/` or equivalent) to confirm how far implementation has progressed.

## 4. Report to user

Summarize in 2-3 lines:
- Active phase number and title.
- How many tasks are Completed vs Open/Started in that phase.
- Any uncommitted changes or Started tasks that need resuming.

## 5. Resume work

Wait for user instruction. Do not auto-start the next task unless the user has previously authorized autonomous phase execution for this session.
