---
name: implement-ideas
description: "Implement approved ideas from Todoist AI Inbox. Creates feature branch, plans, codes, tests, posts status. Triggers on: implement ideas, build ideas."
---

# AI Inbox Implementer

Fetch approved ideas from the Todoist "AI Inbox" / "Implement" section, create a feature branch, plan and implement the feature, then post status back.

---

## Todoist IDs

| Entity | ID |
|--------|-----|
| AI-Inbox project | `{{TODOIST_PROJECT_ID}}` |
| Implement section | `{{IMPLEMENT_SECTION_ID}}` |
| Done section | `{{DONE_SECTION_ID}}` |

## Codebase Hint → Project Directory

| Hint | Directory | Full Path |
|------|-----------|-----------|
| `[project-a]` | `project-a/` | `{{PROJECT_DIR}}/project-a/` |
| `[project-b]` | `project-b/` | `{{PROJECT_DIR}}/project-b/` |
| none | `.` | `{{PROJECT_DIR}}/` |

> **Customize:** Replace the example hints above with your own project subdirectories.
> Must match the hints in plan-ideas/SKILL.md.

---

## Workflow

### Step 1: Fetch tasks from Implement section

```
find-tasks: projectId = "{{TODOIST_PROJECT_ID}}", sectionId = "{{IMPLEMENT_SECTION_ID}}"
```

If no tasks found, report "No tasks to implement" and stop.

### Step 2: Process ONE task at a time

Only implement the first task found. Implementation is heavy — one task per run.

#### 2a. Read full context
- Read title, description, and ALL comments on the task.
- The comments contain the AI's exploration summary from `/plan-ideas` AND the user's implementation instructions.
- This is your spec. Follow the user's instructions in the comments.

#### 2b. Determine project directory
- Look for codebase hints in title or description (e.g. `[project-a]`).
- Map to the project directory using the table above.
- All subsequent file operations should be relative to this directory.

#### 2c. Switch to feature branch (create if needed)
- Generate a branch name from the task title: `feature/<kebab-case-slug>`
- Example: "Add SQLite full-text search to XFR web viewer" → `feature/add-sqlite-fts-to-xfr-web-viewer`
- Try `git checkout feature/<slug>` first (branch may exist from a previous round).
- If the branch does NOT exist, create it: `git checkout -b feature/<slug>`
- This allows iterative rounds on the same task to add commits to the same branch.

#### 2d. Plan the implementation
- Read the project's CLAUDE.md if it exists (for project-specific rules).
- Based on the exploration summary and user comments, create a concrete implementation plan.
- Post the plan as a comment on the Todoist task: "Implementation plan: 1. ... 2. ... 3. ..."
- Keep the plan to 5-10 steps max.

#### 2e. Implement
- Follow the plan step by step.
- Use TDD where applicable: write test first, then implement, then verify.
- Follow existing code patterns in the project.
- Keep changes minimal and focused — only what the task requires.

#### 2f. Verify
- Run the project's test suite if one exists.
- Verify the implementation works as expected.
- If tests fail, fix them before proceeding.

#### 2g. Commit changes
- Stage only the files you changed.
- Write a clean commit message following conventional commits.
- Do NOT push to remote.

#### 2h. Post completion status
- Add a comment to the Todoist task with:
  - What was implemented
  - Files changed
  - Branch name
  - Test results
  - Any follow-up work needed

#### 2i. Move task to Done
- Update the task's sectionId to **"Done"** (ID: `{{DONE_SECTION_ID}}`).

### Step 3: Report

```
Implemented: [task title]
Branch: feature/<slug>
Files changed: X
Tests: passed/failed
Status: → Done
```

---

## Rules

- **Do NOT enter plan mode.** Do NOT use EnterPlanMode or ExitPlanMode. Implement directly — the plan is in the Todoist comments.
- **Do NOT ask questions or wait for input.** This runs headless with no human in the loop. If something is unclear, post questions as a Todoist comment and move the task back to Planned section.
- Only process ONE task per run. Implementation is expensive.
- Follow the user's comments — they are the requirements.
- Follow the project's CLAUDE.md rules if present (EXCEPT "start in plan mode" — override that here).
- Use TDD: write test → implement → verify.
- Do NOT push to remote. Only commit locally.
- Do NOT modify files outside the task's project directory.
- If the task is too large or unclear, post questions as a comment and move back to **Planned** section (`{{PLANNED_SECTION_ID}}`) instead of implementing.
- Keep commits atomic — one logical change per commit.
- Use **WebSearch, not WebFetch** for any research needed during implementation.
- If implementation fails or tests break, post the error as a comment, do NOT move to Done. Leave in Implement for retry.
