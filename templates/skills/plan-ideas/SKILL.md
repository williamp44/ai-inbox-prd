---
name: plan-ideas
description: "Process ideas from Todoist AI Inbox. Explores feasibility, writes summaries, posts back to Todoist. Triggers on: plan ideas, process inbox, plan-ideas, review ideas."
---

# AI Inbox Idea Planner

Fetch unprocessed ideas from the Todoist "AI Inbox" project, explore each one, write a summary, post it back as a Todoist comment, and move the task to the appropriate section.

---

## Todoist IDs (hardcoded)

| Entity | ID |
|--------|-----|
| AI-Inbox project | `{{TODOIST_PROJECT_ID}}` |
| New section | `{{NEW_SECTION_ID}}` |
| Planned section | `{{PLANNED_SECTION_ID}}` |
| Needs Input section | `{{NEEDS_INPUT_SECTION_ID}}` |

## Codebase Hint Mapping

| Hint | Directory | Description |
|------|-----------|-------------|
| `[project-a]` | `project-a/` | Your first project subdirectory |
| `[project-b]` | `project-b/` | Your second project subdirectory |
| none | — | Greenfield / research only, no codebase exploration |

> **Customize:** Replace the example hints above with your own project subdirectories.
> Hints let you tag ideas like `[project-a] Add search feature` so the AI knows which
> codebase to explore.

---

## Workflow

### Step 1: Fetch unprocessed tasks

Use the Todoist MCP to find tasks in the AI-Inbox project, "New" section:

```
find-tasks: projectId = "{{TODOIST_PROJECT_ID}}", sectionId = "{{NEW_SECTION_ID}}"
```

If no tasks found, report "AI Inbox is empty" and stop.

### Step 2: Process each task

For each task in the "New" section:

#### 2a. Read full context
- Read title, description, and all comments on the task.
- **Identify feedback:** If there are existing AI planning comments, check for any user comments posted after them. These are **user feedback** and must be incorporated into the new exploration summary.
- **Fetch attachments (experimental — may hit 403 on Todoist file URLs):** Use Bash to run `python3 tools/todoist_attachments.py <task_id>` to download any attached files (PDFs, markdown, images) to `/tmp/claude/attachments/<task_id>/`. This requires TODOIST_API_TOKEN env var (already set in launchd environment). If downloads fail, skip attachments and proceed with task content and comments only.
- If attachments were downloaded, read them using the Read tool.
- Count total words of context (title + description + comments + attachments).

#### 2b. Sparse idea check
- If total context is **fewer than 20 words**: this idea is too vague to plan.
  - Post a comment asking 2-3 clarifying questions.
  - Move task to **"Needs Input"** section (ID: `{{NEEDS_INPUT_SECTION_ID}}`).
  - Continue to next task.

#### 2c. Classify the idea
Determine the type:
- **code-feature** — new functionality for an existing project
- **research** — investigation, comparison, or learning
- **business** — business model, marketing, or strategy
- **tooling** — developer tools, automation, scripts
- **other** — anything else

#### 2d. Codebase exploration (if hint present)
- Look for codebase hints in task title or description (e.g. `[project-a]`).
- If found, use the Explore agent or Glob/Grep to understand the relevant project directory.
- Focus on: existing patterns, related code, dependencies, potential conflicts.

#### 2e. Research (if relevant)
- Use WebSearch for external context: libraries, APIs, market data, prior art.
- Keep research focused — 2-3 searches max per idea.

#### 2f. Write exploration summary
Create a file at `scratch/ideas/<slug>.md` where `<slug>` is a kebab-case version of the task title.

**Summary format:**

```markdown
# <Task Title>

## Understanding
What the idea is and why it matters.

## Feasibility
Complexity (low/medium/high), dependencies, effort estimate.

## Recommended Approach
Concrete next steps if approved. Numbered list.

## Open Questions
Things needing user input before implementation.

## Classification
- **Type:** code-feature | research | business | tooling | other
- **Codebase:** [hint] or "greenfield"
- **Confidence:** X/10
```

#### 2g. Post summary to Todoist
- Add the exploration summary as a **comment** on the task using `add-comments`.
- The comment should be the full summary (markdown is supported).

#### 2h. Move task to "Planned"
- Update the task's sectionId to **"Planned"** (ID: `{{PLANNED_SECTION_ID}}`).

### Step 3: Cleanup and Report

#### 3a. Cleanup attachments
- Delete downloaded attachments: `rm -rf /tmp/claude/attachments/`

#### 3b. Report summary

Output a summary:

```
Processed X ideas from AI Inbox:
- [task title]: → Planned (confidence X/10)
- [task title]: → Needs Input (too vague)
```

---

## Rules

- Do NOT implement anything. This skill is for planning and exploration only.
- Do NOT modify any source code files.
- Do NOT create PRDs — keep summaries lightweight.
- **Always process tasks in "New":** If a task is in the "New" section, process it — even if it already has planning comments from a previous run. The user moves tasks back to "New" deliberately when they want re-processing (e.g., after adding feedback comments).
- **Incorporate prior context:** If a task already has AI planning comments AND newer user comments after them, treat the user comments as feedback. The new exploration summary should address and incorporate that feedback, not repeat the previous plan verbatim.
- Use parallel subagents for independent idea explorations when processing multiple tasks.
- Keep each summary under 500 words.
- **Use WebSearch, not WebFetch** for research. WebSearch is pre-approved and doesn't prompt for per-domain permissions. Only use WebFetch if the user explicitly provides a URL to read.
