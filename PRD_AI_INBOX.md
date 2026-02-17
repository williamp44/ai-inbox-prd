---
name: ai-inbox
description: >
  AI-powered idea processing pipeline that connects Todoist with Claude Code.
  Automatically explores feasibility of ideas, posts summaries back to Todoist,
  and implements approved tasks. Requires Todoist account, Claude Code CLI,
  and macOS (launchd scheduling). Linux/Windows support via community contribution.
version: "1.0"
author: williamp44
license: MIT

complexity: medium
estimated_build_time: "90 min"
estimated_tasks: 18

prerequisites:
  tools:
    - "Claude Code CLI (authenticated)"
    - "Python 3.8+"
    - "Git"
    - "launchd (macOS) or systemd/cron (Linux/Windows - community contribution)"
  services:
    - "Todoist account (Pro recommended for best experience)"
    - "Todoist MCP server (OAuth via Claude Code)"
  optional:
    - "Memory database (for cross-session context)"

categories:
  - productivity
  - automation
  - ai-agents
  - todoist

execution:
  engines:
    - ralph-loop
    - manual
  default: ralph-loop
  model: sonnet

tested_on:
  - "macOS 14+ (Sonoma)"
  - "Claude Code CLI 0.8+"
  - "Python 3.11"

repository: "https://github.com/williamp44/ai-inbox-prd"
---

# PRD: AI Inbox - Automated Idea Processing Pipeline

## Introduction

AI Inbox is a complete automation system that turns Todoist into an AI-powered idea processor. Drop an idea into a Todoist project, and background agents automatically explore feasibility, post summaries, and implement approved tasks. Built on Claude Code skills and launchd scheduling.

## Goals

- Process ideas from Todoist "AI Inbox" project automatically every 15 minutes
- Generate feasibility summaries with confidence scores and concrete next steps
- Implement approved ideas autonomously with feature branches and TDD
- Support codebase hints (`[project-a]`, `[project-b]`, etc.) for context-aware exploration
- Maintain separation: plan-ideas (exploration) vs implement-ideas (execution)
- Enable both interactive (`/plan-ideas`, `/implement-ideas`) and automated (watchers) modes

## User Configuration

Before building, customize these values to match your environment:

| Variable | Default | Description |
|----------|---------|-------------|
| `{{PROJECT_DIR}}` | `~/ai-inbox` | Your project workspace root |
| `{{CLAUDE_CLI_PATH}}` | `/usr/local/bin/claude` | Path to Claude Code CLI (find with `which claude`) |
| `{{TODOIST_PROJECT_ID}}` | `(your project ID)` | Your AI-Inbox project ID (get from MCP `find-projects`) |
| `{{NEW_SECTION_ID}}` | `(section ID)` | Section for new ideas (get from MCP `find-sections`) |
| `{{PLANNED_SECTION_ID}}` | `(section ID)` | Section for explored ideas (get from MCP `find-sections`) |
| `{{NEEDS_INPUT_SECTION_ID}}` | `(section ID)` | Section for vague ideas (get from MCP `find-sections`) |
| `{{IMPLEMENT_SECTION_ID}}` | `(section ID)` | Section for approved tasks (get from MCP `find-sections`) |
| `{{DONE_SECTION_ID}}` | `(section ID)` | Section for completed tasks (get from MCP `find-sections`) |
| `{{LOG_DIR}}` | `~/plan-ideas-logs` | Directory for watcher logs |
| `{{PYTHON_PATH}}` | `/usr/bin/python3` | Path to Python 3.8+ (find with `which python3`) |

### How to Build

```bash
# 1. Set your Todoist API token
export TODOIST_API_TOKEN=<your-token>

# 2. Run setup interactively (US-000 only — see errors immediately)
./scripts/ralphonce.sh ai_inbox sonnet

# 3. Verify: no {{VARIABLES}} remain (US-000 substituted them)
grep '{{' PRD_AI_INBOX.md | grep -v TODOIST_API_TOKEN

# 4. Let Ralph build the rest unattended
./scripts/ralph.sh ai_inbox 20 2 sonnet
```

**Why two steps?** US-000 detects your environment, creates the Todoist project/sections, and substitutes all `{{VARIABLES}}` in the PRD. Running it with `ralphonce.sh` lets you see any missing prerequisites or errors before Ralph starts the unattended build. If US-000 fails, fix the issue and re-run `ralphonce.sh`.

> **Manual alternative:** If you prefer to configure manually, search this PRD for `{{VARIABLE}}` and replace with your values, then run `scripts/ralph.sh` directly.

## Task Summary

**Total Tasks**: 19 (15 implementation + 1 setup + 3 reviews)
**Estimated Time**: ~95 min (~1.5 hours)
**Progress**: 0/19 complete (0%)
**Status**: NOT STARTED
**Next Task**: US-000

## Task Dependencies

```mermaid
graph TD
    US000[US-000: Setup & Configure] --> US001[US-001: Verify Todoist MCP]
    US001 --> US002[US-002: Verify Todoist structure]
    US002 --> US003[US-003: Create plan-ideas skill]
    US003 --> US004[US-004: Test plan-ideas interactively]
    US004 --> REVIEW1[🚧 US-REVIEW-S1]

    REVIEW1 --> US005[US-005: Create plan watcher script]
    US005 --> US006[US-006: Create plan launchd plist]
    US006 --> US007[US-007: Test plan automation]
    US007 --> REVIEW2[🚧 US-REVIEW-S2]

    REVIEW2 --> US008[US-008: Create implement-ideas skill]
    US008 --> US009[US-009: Test implement-ideas interactively]
    US009 --> US010[US-010: Create implement watcher script]
    US010 --> US011[US-011: Create implement launchd plist]
    US011 --> US012[US-012: Test implement automation]
    US012 --> REVIEW3[🚧 US-REVIEW-S3]

    REVIEW3 --> US013[US-013: Create helper scripts]
    US013 --> US014[US-014: End-to-end test]
    US014 --> US015[US-015: Create documentation]
    US015 --> REVIEWFINAL[🚧 US-REVIEW-FINAL]
```

---

## Sprint 1: Todoist Integration & Plan Skill (~25 min)
**Priority:** HIGH
**Purpose:** Set up Todoist MCP connection and create interactive idea planning skill
**Status:** NOT STARTED

- [ ] **US-000** Setup & Configure environment (~5 min)
- [ ] **US-001** Verify Todoist MCP connection (~5 min)
- [ ] **US-002** Verify Todoist project structure (~2 min)
- [ ] **US-003** Create plan-ideas skill (~10 min, ~150 lines)
- [ ] **US-004** Test plan-ideas skill interactively (~5 min)
- [ ] **US-REVIEW-S1** Sprint 1 Review 🚧 GATE (~5 min)

---

### US-000: Setup & Configure environment (~5 min)

> **Reusable pattern:** This bootstrap task auto-detects the user's environment and
> substitutes all `{{VARIABLES}}` in the PRD. Adapt this pattern for any PRD that
> needs environment-specific configuration.

**Implementation:**
- Action: Detect environment, create Todoist resources, substitute variables in this PRD
- Prerequisites: `TODOIST_API_TOKEN` env var must be set
- Reference: User Configuration table above

**Approach:**

1. **Check prerequisites:**
   - Run: `which claude` — capture path as `CLAUDE_CLI_PATH`
   - Run: `which python3` — capture path as `PYTHON_PATH`
   - Read env: `TODOIST_API_TOKEN` — fail-fast if not set
   - Detect: `$HOME` as `HOME_DIR`
   - Detect: current working directory as `PROJECT_DIR`
   - Verify: Todoist MCP configured (`grep todoist` in `.claude/mcp-servers.json`)
   - If any prerequisite missing, report what's missing and STOP

2. **Create Todoist project + sections via MCP:**
   - Run MCP `find-projects` — check if "AI-Inbox" already exists
   - If not found: `add-projects` with name "AI-Inbox"
   - Capture `TODOIST_PROJECT_ID` from response
   - Run MCP `add-sections` for: New, Planned, Needs Input, Implement, Done
   - Capture all 5 section IDs from responses:
     - `NEW_SECTION_ID`, `PLANNED_SECTION_ID`, `NEEDS_INPUT_SECTION_ID`
     - `IMPLEMENT_SECTION_ID`, `DONE_SECTION_ID`

3. **Set LOG_DIR:**
   - Default: `$HOME/plan-ideas-logs`

4. **Substitute all `{{VARIABLES}}` in this PRD file:**
   - Replace `{{PROJECT_DIR}}` → detected project dir
   - Replace `{{CLAUDE_CLI_PATH}}` → output of `which claude`
   - Replace `{{PYTHON_PATH}}` → output of `which python3`
   - Replace `{{TODOIST_PROJECT_ID}}` → captured from MCP
   - Replace `{{NEW_SECTION_ID}}` → captured from MCP
   - Replace `{{PLANNED_SECTION_ID}}` → captured from MCP
   - Replace `{{NEEDS_INPUT_SECTION_ID}}` → captured from MCP
   - Replace `{{IMPLEMENT_SECTION_ID}}` → captured from MCP
   - Replace `{{DONE_SECTION_ID}}` → captured from MCP
   - Replace `{{LOG_DIR}}` → `$HOME/plan-ideas-logs`
   - Do NOT replace `{{TODOIST_API_TOKEN}}` in the PRD (token stays in env only, never written to files tracked by git)

5. **Also substitute variables in template files** (if `templates/` directory exists):
   - Apply same replacements to all files under `templates/`

**Acceptance Criteria:**
- Run: `grep '{{' PRD.md | grep -v TODOIST_API_TOKEN`
- Expected: No matches (all variables substituted except token)
- Run: MCP `find-projects` — search for "AI-Inbox"
- Expected: Project exists with correct ID
- Run: MCP `find-sections` with project ID
- Expected: 5 sections (New, Planned, Needs Input, Implement, Done)
- Run: `which claude && which python3`
- Expected: Both return valid paths that match substituted values in PRD

---

### US-001: Verify Todoist MCP connection (~5 min)

**Implementation:**
- Tool: Todoist MCP (already installed via `claude mcp add`)
- Verification: Run MCP commands interactively
- Reference: `.claude/mcp-servers.json` should contain todoist entry

**Approach:**
- Open Claude Code and verify Todoist MCP tools available
- Test read: `find-projects` to list projects
- Test write: Create a test project, add section, create task, add comment
- Test move: Move task between sections (critical for workflow)
- Clean up: Delete test project
- **Functional:** All MCP operations are impure (I/O), that's expected
- Do NOT install MCP if already installed (check first)
- Do NOT use Todoist REST API directly (use MCP tools)
- Do NOT skip verification (moving tasks between sections is critical)

**Acceptance Criteria:**
- Run: Claude Code, execute `find-projects` MCP tool
- Expected: Returns list of Todoist projects (exit 0)
- Test: Create project → add section → create task → move task → delete project
- Expected: All operations succeed
- Verify: `cat ~/.claude/mcp-servers.json | grep todoist`
- Expected: Contains todoist MCP configuration

### US-002: Verify Todoist project structure (~2 min)

**Implementation:**
- Tool: Todoist MCP tools
- Verification: Confirm US-000 created the project and sections correctly
- Reference: IDs already substituted in this PRD by US-000

**Approach:**
- Run MCP `find-projects` — verify "AI-Inbox" project exists
- Run MCP `find-sections` with project ID — verify all 5 sections exist
- Test: Create a sample task in "New" section, then delete it
- Verify this PRD has real IDs (not {{VARIABLES}}) in the User Configuration table
- Do NOT create duplicate projects or sections
- Do NOT skip the sample task test (validates full write path)

**Acceptance Criteria:**
- Todoist has project "AI-Inbox" with 5 sections
- Run: `find-sections` MCP tool with project ID
- Expected: Returns 5 sections (New, Planned, Needs Input, Implement, Done)
- Test: Sample task created in "New" section and visible in Todoist, then deleted
- Run: `grep '{{TODOIST_PROJECT_ID}}' PRD.md`
- Expected: No matches (US-000 already substituted real values)

### US-003: Create plan-ideas skill (~10 min, ~150 lines)

**Implementation:**
- File: `{{PROJECT_DIR}}/.claude/skills/plan-ideas/SKILL.md` (create new)
- Content: Skill definition with workflow instructions for Claude
- Target: ~150 lines (frontmatter + workflow + rules + examples)

**Approach:**
- Create skill directory structure
- Write YAML frontmatter (name, description, triggers)
- Document workflow: fetch tasks → explore → summarize → comment → move
- Include Todoist IDs table (project, sections) using {{VARIABLES}}
- Include codebase hint mapping table ({{PROJECT_DIR}} relative paths)
- Add sparse idea handling (< 20 words → Needs Input)
- Add exploration summary format template
- **Functional:** Skill is pure documentation, but instructs impure operations (MCP, file I/O)
- Do NOT implement automation yet (interactive skill only)
- Do NOT hardcode personal paths (use {{VARIABLES}})
- Do NOT skip codebase hint table (enables context-aware exploration)

**Acceptance Criteria:**
- File exists: `{{PROJECT_DIR}}/.claude/skills/plan-ideas/SKILL.md`
- Run: `head -20 {{PROJECT_DIR}}/.claude/skills/plan-ideas/SKILL.md`
- Expected: Contains YAML frontmatter with name: plan-ideas
- Content includes: Todoist IDs table, workflow steps, codebase hints, summary format
- Run: `grep "{{TODOIST_PROJECT_ID}}" {{PROJECT_DIR}}/.claude/skills/plan-ideas/SKILL.md`
- Expected: Found (variables used, not hardcoded values)

### US-004: Test plan-ideas skill interactively (~5 min)

**Implementation:**
- Action: Create test idea in Todoist, run `/plan-ideas` in Claude Code
- Verification: Task explored, summary written, comment posted, task moved
- Reference: Example exploration in `scratch/ideas/`

**Approach:**
- Create test task in Todoist "AI-Inbox / New" with 2-3 sentences context
- Add codebase hint: `[project-a]` or `[project-b]`
- Open Claude Code, run `/plan-ideas`
- Verify: AI reads task, explores codebase, writes summary to `scratch/ideas/<slug>.md`
- Verify: Summary posted as comment on Todoist task
- Verify: Task moved to "Planned" section
- Test sparse idea: Create vague task (< 20 words), verify moved to "Needs Input" with questions
- Do NOT test automation yet (Sprint 2)
- Do NOT skip sparse idea test (critical for workflow)
- Do NOT leave test tasks in Todoist (clean up after verification)

**Acceptance Criteria:**
- Test 1: Full idea with codebase hint
  - Expected: Summary file created in `scratch/ideas/`, comment posted, task in "Planned"
- Test 2: Sparse idea (< 20 words)
  - Expected: Clarifying questions posted as comment, task in "Needs Input"
- Run: `ls scratch/ideas/ | wc -l`
- Expected: At least 1 summary file exists
- Verify: Todoist task has comment with exploration summary

### US-REVIEW-S1: Sprint 1 Review 🚧 GATE (~5 min)

**Scope:** US-001, US-002, US-003, US-004

**Review Steps:**
- Run: `cat ~/.claude/mcp-servers.json | grep todoist`
- Expected: Todoist MCP configured
- Verify: Todoist "AI-Inbox" project exists with 5 sections
- Run: `ls -la {{PROJECT_DIR}}/.claude/skills/plan-ideas/SKILL.md`
- Expected: File exists, size > 3KB
- Run: `ls scratch/ideas/ | head -5`
- Expected: At least 1 exploration summary file
- Verify: Test task in Todoist has comment and is in "Planned" or "Needs Input" section

**Linus 5-Layer Analysis:**
1. **Data Structure Analysis**:
   - Core data: Todoist tasks (title, description, comments, section)
   - Flow: Todoist API → MCP → Claude → summary file + comment → section update
   - No unnecessary copying (MCP handles serialization)
2. **Special Case Identification**:
   - Sparse ideas (< 20 words) → special handling (Needs Input section)
   - Codebase hints → optional directory exploration
   - Are these real business logic or patches? Real - different workflows for different inputs
3. **Complexity Review**:
   - Essence: Fetch task, analyze, summarize, post back
   - Concepts: MCP tools, file I/O, section management, codebase exploration
   - Can reduce? No - minimal viable workflow
4. **Destructive Analysis**:
   - Affects existing Todoist tasks (moves between sections)
   - Backward compatible? Yes - non-destructive (only adds comments, moves tasks)
   - Breaking changes? No
5. **Practicality Verification**:
   - Problem: Ideas sit unprocessed in Todoist
   - Users: Single user for v1.0
   - Complexity matches? Yes - simple workflow, straightforward implementation

**Taste Score:** Good taste

**Test File Checks:**
- N/A (no test files in this sprint - skill testing is interactive)

**Cross-Task Checks:**
- Skill references correct Todoist project/section IDs?
- Codebase hints map to actual directories in {{PROJECT_DIR}}?
- No hardcoded personal paths?

**Gate:**
- If issues found: Create fix tasks (US-001a, etc.), output `<review-issues-found/>`
- If clean: Mark [x], commit "docs: US-REVIEW-S1 complete", output `<review-passed/>`

---

## Sprint 2: Plan Automation (~20 min)
**Priority:** HIGH
**Purpose:** Create background automation for idea planning with launchd scheduling
**Status:** NOT STARTED

- [ ] **US-005** Create plan watcher script (~10 min, ~120 lines) [depends: US-003]
- [ ] **US-006** Create plan launchd plist (~5 min, ~30 lines)
- [ ] **US-007** Test plan automation end-to-end (~5 min)
- [ ] **US-REVIEW-S2** Sprint 2 Review 🚧 GATE (~5 min)

---

### US-005: Create plan watcher script (~10 min, ~120 lines)

**Implementation:**
- File: `{{PROJECT_DIR}}/tools/plan_ideas_watcher.py` (create new)
- Functions: Pure helpers for command building + impure main loop
- Target: ~120 lines (lock file handling, logging, subprocess execution)

**Approach:**
- Create `tools/plan_ideas_watcher.py` with these functions:
  - `build_claude_command() -> list[str]`: Pure - constructs command args
  - `read_skill_file() -> str`: Impure - reads SKILL.md content
  - `run_with_lock()`: Impure - main loop with lock file, timeout, logging
- Lock file: `/tmp/plan_ideas_watcher.lock` (prevents concurrent runs)
- Timeout: 10 minutes (kill if hung)
- Logging: `{{LOG_DIR}}/watcher.log` (append mode, timestamp each run)
- Execution: Read skill file, pipe to `claude -p -` with `--allowedTools` whitelist
- **Functional:** Separate pure command building from impure execution
- Do NOT use `/plan-ideas` syntax (skills don't work in headless mode)
- Do NOT allow arbitrary Bash (whitelist MCP tools + Read/Write/WebSearch)
- Do NOT skip timeout (prevents runaway processes)

**Acceptance Criteria:**
- File created: `{{PROJECT_DIR}}/tools/plan_ideas_watcher.py`
- Run: `python3 {{PROJECT_DIR}}/tools/plan_ideas_watcher.py --help` (if argparse added)
- Expected: Help text or clean execution
- Run: `grep "build_claude_command" {{PROJECT_DIR}}/tools/plan_ideas_watcher.py`
- Expected: Found (pure function exists)
- Run: `grep "allowedTools" {{PROJECT_DIR}}/tools/plan_ideas_watcher.py`
- Expected: Contains tool whitelist for MCP + basic tools

### US-006: Create plan launchd plist (~5 min, ~30 lines)

**Implementation:**
- File: `{{PROJECT_DIR}}/tools/com.plan-ideas.watcher.plist` (create new)
- Content: launchd configuration for periodic execution
- Target: ~30 lines XML

**Approach:**
- Create launchd plist with:
  - Label: `com.plan-ideas.watcher`
  - Program: `{{PYTHON_PATH}}`
  - ProgramArguments: path to `plan_ideas_watcher.py`
  - StartInterval: 900 (15 minutes)
  - StandardOutPath: `{{LOG_DIR}}/launchd.out`
  - StandardErrorPath: `{{LOG_DIR}}/launchd.err`
  - RunAtLoad: true
- Reference: macOS launchd format (XML plist)
- Do NOT use deprecated `load/unload` commands (use `bootstrap/bootout`)
- Do NOT hardcode paths (use {{VARIABLES}})
- Do NOT set KeepAlive true (use StartInterval instead)

**Acceptance Criteria:**
- File exists: `{{PROJECT_DIR}}/tools/com.plan-ideas.watcher.plist`
- Run: `plutil -lint {{PROJECT_DIR}}/tools/com.plan-ideas.watcher.plist`
- Expected: "OK" (valid plist)
- Run: `grep "StartInterval" {{PROJECT_DIR}}/tools/com.plan-ideas.watcher.plist`
- Expected: Found with value 900
- Run: `grep "{{PYTHON_PATH}}" {{PROJECT_DIR}}/tools/com.plan-ideas.watcher.plist`
- Expected: Found (uses variable, not hardcoded)

### US-007: Test plan automation end-to-end (~5 min)

**Implementation:**
- Action: Install launchd plist, create test task, wait for automation
- Verification: Task processed without human interaction
- Reference: macOS launchd commands (bootstrap, kickstart)

**Approach:**
- Copy plist to `~/Library/LaunchAgents/com.plan-ideas.watcher.plist`
- Load: `launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.plan-ideas.watcher.plist`
- Kickstart: `launchctl kickstart -k gui/$(id -u)/com.plan-ideas.watcher`
- Create test task in Todoist "AI-Inbox / New" with full context
- Wait ~30 seconds (watcher runs immediately on kickstart)
- Verify: Task moved to "Planned", comment posted, summary file created
- Check logs: `tail -20 {{LOG_DIR}}/watcher.log`
- Clean up: `launchctl bootout gui/$(id -u)/com.plan-ideas.watcher` (optional, for testing)
- Do NOT use `load/unload` (deprecated)
- Do NOT skip log verification (confirms automation worked)
- Do NOT leave test tasks (clean up Todoist after verification)

**Acceptance Criteria:**
- Run: `launchctl list | grep plan-ideas`
- Expected: Shows service loaded
- Test: Create task in Todoist "New" section, wait 30 seconds
- Expected: Task moved to "Planned", summary file exists, comment posted
- Run: `tail -5 {{LOG_DIR}}/watcher.log`
- Expected: Recent log entry showing successful run
- Verify: No errors in `{{LOG_DIR}}/launchd.err`

### US-REVIEW-S2: Sprint 2 Review 🚧 GATE (~5 min)

**Scope:** US-005, US-006, US-007

**Review Steps:**
- Run: `ls -la {{PROJECT_DIR}}/tools/plan_ideas_watcher.py {{PROJECT_DIR}}/tools/com.plan-ideas.watcher.plist`
- Expected: Both files exist
- Run: `plutil -lint {{PROJECT_DIR}}/tools/com.plan-ideas.watcher.plist`
- Expected: OK
- Run: `launchctl list | grep plan-ideas`
- Expected: Service loaded and running
- Run: `tail -10 {{LOG_DIR}}/watcher.log`
- Expected: Recent successful run log entries
- Verify: Test task was processed automatically (moved to "Planned")

**Linus 5-Layer Analysis:**
1. **Data Structure Analysis**:
   - Core data: Watcher script (Python), launchd config (plist), logs (text)
   - Flow: launchd → watcher → Claude CLI → SKILL.md → MCP → Todoist
   - Unnecessary copying? No - each step transforms data appropriately
2. **Special Case Identification**:
   - Lock file prevents concurrent runs
   - Timeout kills hung processes
   - Are these real logic or patches? Real - prevent resource exhaustion
3. **Complexity Review**:
   - Essence: Schedule periodic execution of idea planning
   - Concepts: launchd, lock files, timeouts, logging, subprocess
   - Reduce? No - minimal for production automation
4. **Destructive Analysis**:
   - Affects: System-level launchd configuration
   - Backward compatible? Yes - non-destructive (only adds new service)
   - Breaking? No - isolated to new service
5. **Practicality Verification**:
   - Problem: Manual execution not practical for continuous monitoring
   - Frequency: Every 15 minutes is reasonable for async idea processing
   - Complexity matches? Yes - standard automation pattern

**Taste Score:** Good taste

**Test File Checks:**
- N/A (no unit tests for watcher - integration test in US-007)

**Cross-Task Checks:**
- Watcher script references correct SKILL.md path?
- Plist uses correct Python path and script path?
- Log directory exists or is created?
- No hardcoded personal paths (all use {{VARIABLES}})?

**Gate:**
- If issues found: Create fix tasks, output `<review-issues-found/>`
- If clean: Mark [x], commit "docs: US-REVIEW-S2 complete", output `<review-passed/>`

---

## Sprint 3: Implement Automation (~30 min)
**Priority:** HIGH
**Purpose:** Create implementation skill and automation for approved ideas
**Status:** NOT STARTED

- [ ] **US-008** Create implement-ideas skill (~12 min, ~200 lines) [depends: US-003]
- [ ] **US-009** Test implement-ideas skill interactively (~5 min)
- [ ] **US-010** Create implement watcher script (~8 min, ~150 lines) [depends: US-005]
- [ ] **US-011** Create implement launchd plist (~3 min, ~30 lines) [depends: US-006]
- [ ] **US-012** Test implement automation end-to-end (~7 min)
- [ ] **US-REVIEW-S3** Sprint 3 Review 🚧 GATE (~5 min)

---

### US-008: Create implement-ideas skill (~12 min, ~200 lines)

**Implementation:**
- File: `{{PROJECT_DIR}}/.claude/skills/implement-ideas/SKILL.md` (create new)
- Content: Skill for implementing approved ideas with TDD workflow
- Target: ~200 lines (frontmatter + workflow + rules + safety)

**Approach:**
- Create skill directory structure
- Write YAML frontmatter (name, description, triggers)
- Document workflow: fetch from Implement → read context → branch → plan → TDD → commit → status → Done
- Include codebase hint mapping (same as plan-ideas)
- Add safety rules: only safe git commands, no push, no force, no arbitrary Bash
- Add TDD requirement: write test → implement → verify
- Document failure handling: post questions → move back to Planned
- **Functional:** Skill instructs TDD workflow (pure functions where applicable)
- Do NOT allow destructive git ops (push, force, reset --hard)
- Do NOT skip branch creation (each task gets feature branch)
- Do NOT implement without tests (TDD required)

**Acceptance Criteria:**
- File exists: `{{PROJECT_DIR}}/.claude/skills/implement-ideas/SKILL.md`
- Run: `head -20 {{PROJECT_DIR}}/.claude/skills/implement-ideas/SKILL.md`
- Expected: YAML frontmatter with name: implement-ideas
- Content includes: Workflow (fetch → branch → TDD → commit → Done), safety rules, codebase hints
- Run: `grep "TDD" {{PROJECT_DIR}}/.claude/skills/implement-ideas/SKILL.md | wc -l`
- Expected: Multiple mentions (TDD workflow documented)

### US-009: Test implement-ideas skill interactively (~5 min)

**Implementation:**
- Action: Move test task to Implement section, run `/implement-ideas`
- Verification: Feature branch created, code written with tests, committed
- Reference: Feature branch naming: `feature/<kebab-case-slug>`

**Approach:**
- Create simple test task in Todoist (e.g., "Add greeting function to helpers module")
- Add exploration summary as comment (mimic plan-ideas output)
- Move task to "AI-Inbox / Implement" section
- Open Claude Code, run `/implement-ideas`
- Verify: Feature branch created (`feature/add-greeting-function`)
- Verify: Test file created first, then implementation (TDD)
- Verify: All tests pass, code committed
- Verify: Comment posted to Todoist with status
- Verify: Task moved to "Done" section
- Do NOT test automation yet (US-012)
- Do NOT skip TDD verification (critical for code quality)
- Do NOT push branch (local only for v1.0)

**Acceptance Criteria:**
- Test: Simple implementation task in "Implement" section
- Run: `/implement-ideas` in Claude Code
- Expected: Feature branch created, tests + implementation committed
- Run: `git log --oneline | head -5`
- Expected: Recent commit for test task
- Run: `git branch | grep feature/`
- Expected: Feature branch exists
- Verify: Todoist task has status comment and is in "Done" section

### US-010: Create implement watcher script (~8 min, ~150 lines)

**Dependencies:** US-005 (plan watcher serves as template)

**Implementation:**
- File: `{{PROJECT_DIR}}/tools/implement_ideas_watcher.py` (create new)
- Functions: Similar to plan watcher but with stricter tool whitelist
- Target: ~150 lines

**Approach:**
- Copy structure from `plan_ideas_watcher.py`
- Modify:
  - Lock file: `/tmp/implement_ideas_watcher.lock` (separate from plan watcher)
  - Timeout: 20 minutes (implementation takes longer)
  - Skill file: `implement-ideas/SKILL.md`
  - Tool whitelist: Add git (checkout, branch, add, commit, status, diff, log), pytest, npm
  - Logging: `{{LOG_DIR}}/implement-watcher.log`
- **Functional:** Reuse pure functions from plan watcher (command building)
- Do NOT allow git push, force, reset --hard
- Do NOT share lock file with plan watcher (allow concurrent runs)
- Do NOT skip git command whitelist (safety critical)

**Acceptance Criteria:**
- File created: `{{PROJECT_DIR}}/tools/implement_ideas_watcher.py`
- Run: `grep "git" {{PROJECT_DIR}}/tools/implement_ideas_watcher.py`
- Expected: Git commands in allowed list (checkout, branch, add, commit, status, diff, log)
- Run: `grep "push\|force\|reset --hard" {{PROJECT_DIR}}/tools/implement_ideas_watcher.py`
- Expected: NOT found (destructive commands excluded)
- Run: `grep "/tmp/implement_ideas_watcher.lock" {{PROJECT_DIR}}/tools/implement_ideas_watcher.py`
- Expected: Found (separate lock file)

### US-011: Create implement launchd plist (~3 min, ~30 lines)

**Dependencies:** US-006 (plan plist serves as template)

**Implementation:**
- File: `{{PROJECT_DIR}}/tools/com.implement-ideas.watcher.plist` (create new)
- Content: launchd config with 30-minute interval
- Target: ~30 lines XML

**Approach:**
- Copy structure from `com.plan-ideas.watcher.plist`
- Modify:
  - Label: `com.implement-ideas.watcher`
  - ProgramArguments: path to `implement_ideas_watcher.py`
  - StartInterval: 1800 (30 minutes, less frequent than planning)
  - StandardOutPath: `{{LOG_DIR}}/implement-launchd.out`
  - StandardErrorPath: `{{LOG_DIR}}/implement-launchd.err`
- Do NOT use same interval as plan watcher (implementation is heavier)
- Do NOT reuse same log files (separate for debugging)

**Acceptance Criteria:**
- File exists: `{{PROJECT_DIR}}/tools/com.implement-ideas.watcher.plist`
- Run: `plutil -lint {{PROJECT_DIR}}/tools/com.implement-ideas.watcher.plist`
- Expected: OK
- Run: `grep "StartInterval" {{PROJECT_DIR}}/tools/com.implement-ideas.watcher.plist`
- Expected: Found with value 1800 (30 minutes)
- Run: `grep "implement_ideas_watcher.py" {{PROJECT_DIR}}/tools/com.implement-ideas.watcher.plist`
- Expected: Found (correct script path)

### US-012: Test implement automation end-to-end (~7 min)

**Implementation:**
- Action: Install implement watcher, create approved task, verify automation
- Verification: Code implemented, committed, task moved to Done
- Reference: Full pipeline (New → Planned → Implement → Done)

**Approach:**
- Copy plist to `~/Library/LaunchAgents/com.implement-ideas.watcher.plist`
- Load: `launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.implement-ideas.watcher.plist`
- Kickstart: `launchctl kickstart -k gui/$(id -u)/com.implement-ideas.watcher`
- Create test task: "Add hello_world() function to tools/helpers.py"
- Add comment with exploration summary (mimic plan-ideas)
- Move to "Implement" section
- Wait ~30 seconds (kickstart runs immediately)
- Verify: Feature branch created, test + implementation committed, task in "Done"
- Check logs: `tail -20 {{LOG_DIR}}/implement-watcher.log`
- Verify: No errors in `{{LOG_DIR}}/implement-launchd.err`
- Do NOT skip full pipeline test (critical integration point)
- Do NOT leave test code uncommitted (watcher should commit)

**Acceptance Criteria:**
- Run: `launchctl list | grep implement-ideas`
- Expected: Service loaded
- Test: Task in "Implement" section, wait 30 seconds
- Expected: Task in "Done", feature branch exists, code committed
- Run: `git log --oneline | head -3`
- Expected: Recent commit for test task
- Run: `git branch | grep feature/`
- Expected: Feature branch for test task exists
- Run: `tail -5 {{LOG_DIR}}/implement-watcher.log`
- Expected: Recent successful run

### US-REVIEW-S3: Sprint 3 Review 🚧 GATE (~5 min)

**Scope:** US-008, US-009, US-010, US-011, US-012

**Review Steps:**
- Run: `ls -la {{PROJECT_DIR}}/.claude/skills/implement-ideas/SKILL.md`
- Expected: File exists, size > 4KB
- Run: `ls -la {{PROJECT_DIR}}/tools/implement_ideas_watcher.py {{PROJECT_DIR}}/tools/com.implement-ideas.watcher.plist`
- Expected: Both files exist
- Run: `launchctl list | grep implement-ideas`
- Expected: Service loaded
- Run: `tail -10 {{LOG_DIR}}/implement-watcher.log`
- Expected: Recent successful run
- Verify: Test task was implemented automatically (in "Done", code committed)

**Linus 5-Layer Analysis:**
1. **Data Structure Analysis**:
   - Core data: Implementation skill, watcher, launchd config, git branches
   - Flow: Todoist Implement → watcher → Claude → TDD → git commit → Done
   - Copying? No - each transformation necessary
2. **Special Case Identification**:
   - Separate lock file for implement vs plan watchers (concurrent execution)
   - Longer timeout (20 min vs 10 min) for implementation
   - Stricter tool whitelist (git commands restricted)
   - Are these real logic? Yes - safety + resource management
3. **Complexity Review**:
   - Essence: Automated implementation with TDD + git workflow
   - Concepts: launchd, locks, timeouts, git, TDD, MCP
   - Reduce? No - minimal for safe automation
4. **Destructive Analysis**:
   - Affects: Git branches, code files, Todoist tasks
   - Backward compatible? Yes - creates new branches, doesn't modify existing
   - Breaking? No - isolated to feature branches
5. **Practicality Verification**:
   - Problem: Approved ideas sit unimplemented
   - Frequency: 30 min interval reasonable (implementation is heavy)
   - Complexity matches? Yes - automation + safety = necessary complexity

**Taste Score:** Good taste

**Test File Checks:**
- Verify TDD workflow: test files created BEFORE implementation?
- Git history shows test commit before feature commit?

**Cross-Task Checks:**
- Both watchers can run concurrently (separate lock files)?
- Implement watcher uses correct SKILL.md path?
- Git command whitelist complete but not excessive?
- No destructive git commands in allowed list?

**Gate:**
- If issues found: Create fix tasks, output `<review-issues-found/>`
- If clean: Mark [x], commit "docs: US-REVIEW-S3 complete", output `<review-passed/>`

---

## Sprint 4: Documentation & Helpers (~15 min)
**Priority:** MEDIUM
**Purpose:** Create helper scripts and documentation for distribution
**Status:** NOT STARTED

- [ ] **US-013** Create helper scripts for management (~7 min, ~80 lines)
- [ ] **US-014** End-to-end pipeline test (~5 min)
- [ ] **US-015** Create CUSTOMIZE.md and reference docs (~8 min, ~200 lines)
- [ ] **US-REVIEW-FINAL** Final Cross-Sprint Review 🚧 GATE (~10 min)

---

### US-013: Create helper scripts for management (~7 min, ~80 lines)

**Implementation:**
- Files:
  - `{{PROJECT_DIR}}/tools/todoist_check.py` (create new, ~40 lines)
  - `{{PROJECT_DIR}}/tools/watcher_status.sh` (create new, ~40 lines)
- Purpose: Debugging and status checking helpers
- Target: ~80 lines total

**Approach:**
- Create `todoist_check.py`:
  - Pure function: `check_todoist_connection() -> dict`
  - Impure: Test MCP connection, list projects, find AI-Inbox, list sections
  - Output: JSON with status (connected, project found, sections)
- Create `watcher_status.sh`:
  - Check if both watchers loaded: `launchctl list | grep -E "plan|implement"`
  - Show recent logs: `tail -5` for both watcher logs
  - Show next scheduled run times
- **Functional:** `check_todoist_connection()` is pure data transformation
- Do NOT make modifications (read-only helpers)
- Do NOT hardcode paths (use {{VARIABLES}} in comments)

**Acceptance Criteria:**
- Files created: `todoist_check.py`, `watcher_status.sh`
- Run: `python3 {{PROJECT_DIR}}/tools/todoist_check.py`
- Expected: JSON output with connection status
- Run: `bash {{PROJECT_DIR}}/tools/watcher_status.sh`
- Expected: Shows both watchers loaded, recent log entries
- Run: `grep "{{" {{PROJECT_DIR}}/tools/todoist_check.py`
- Expected: Uses variables for project IDs

### US-014: End-to-end pipeline test (~5 min)

**Implementation:**
- Action: Test full pipeline (New → Planned → Implement → Done)
- Verification: Complete automation without human intervention
- Reference: Previous tests (US-007, US-012)

**Approach:**
- Create test idea in Todoist "AI-Inbox / New": "Add unit test for todoist_check.py"
- Wait for plan watcher to process (~15 min max)
- Verify: Task in "Planned" with exploration summary comment
- Manually move to "Implement" (simulating user approval)
- Wait for implement watcher to process (~30 min max)
- Verify: Task in "Done", feature branch created, test + code committed
- Check both logs for successful execution
- Do NOT skip waiting periods (verify real automation)
- Do NOT manually execute skills (test automation, not interactive mode)

**Acceptance Criteria:**
- Test: Create idea in "New", wait for automation
- Expected: Task moves to "Planned" automatically within 15 min
- Test: Move to "Implement", wait for automation
- Expected: Task in "Done", code committed within 30 min
- Run: `tail -10 {{LOG_DIR}}/watcher.log`
- Expected: Shows successful plan execution
- Run: `tail -10 {{LOG_DIR}}/implement-watcher.log`
- Expected: Shows successful implementation
- Run: `git log --oneline | head -3`
- Expected: Recent commit for test task

### US-015: Create CUSTOMIZE.md and reference docs (~8 min, ~200 lines)

**Implementation:**
- Files:
  - `CUSTOMIZE.md` (create new, ~100 lines)
  - `references/architecture.md` (create new, ~50 lines)
  - `references/macos-launchd.md` (create new, ~50 lines)
- Purpose: Guide users through setup and customization
- Target: ~200 lines total

**Approach:**
- Create `CUSTOMIZE.md`:
  - Step-by-step setup guide
  - Prerequisites checklist
  - Variable replacement instructions (find/replace {{VARS}})
  - Todoist setup (project + sections)
  - launchd installation commands
  - Verification steps
- Create `references/architecture.md`:
  - System diagram (text-based or mermaid)
  - Component descriptions (skills, watchers, launchd)
  - Data flow (Todoist → MCP → Claude → git)
- Create `references/macos-launchd.md`:
  - launchd primer (bootstrap, kickstart, bootout)
  - Debugging tips (check logs, list services)
  - Common issues and fixes
- Do NOT include Linux/Windows instructions yet (community contribution)
- Do NOT hardcode values (show examples with {{VARIABLES}})

**Acceptance Criteria:**
- Files created: `CUSTOMIZE.md`, `references/architecture.md`, `references/macos-launchd.md`
- Run: `wc -l CUSTOMIZE.md references/*.md`
- Expected: ~200 lines total
- Content: CUSTOMIZE.md includes step-by-step setup, variable replacement guide
- Content: architecture.md includes system diagram, component descriptions
- Content: macos-launchd.md includes commands (bootstrap, kickstart), debugging tips
- Run: `grep "{{" CUSTOMIZE.md`
- Expected: Examples use variables, not hardcoded values

### US-REVIEW-FINAL: Final Cross-Sprint Review 🚧 GATE (~10 min)

**Scope:** All sprints (US-001 through US-015)

**Purpose:** Verify cross-sprint consistency and overall quality after all individual sprint reviews have passed.

**Review Steps:**
- Run: `git log --oneline | grep "US-REVIEW"`
- Expected: Contains US-REVIEW-S1, US-REVIEW-S2, US-REVIEW-S3 commits
- Run: `ls -la {{PROJECT_DIR}}/.claude/skills/*/SKILL.md`
- Expected: Both plan-ideas and implement-ideas skills exist
- Run: `ls -la {{PROJECT_DIR}}/tools/*.py {{PROJECT_DIR}}/tools/*.plist`
- Expected: All watcher scripts and plists exist
- Run: `launchctl list | grep -E "plan|implement"`
- Expected: Both services loaded
- Run: `ls -la CUSTOMIZE.md references/*.md`
- Expected: Documentation files exist
- Verify: End-to-end test completed successfully (US-014)

**Cross-Sprint Consistency Checks:**
- Variable naming consistent across all files ({{PROJECT_DIR}}, {{TODOIST_PROJECT_ID}}, etc.)?
- Todoist section IDs match across plan-ideas and implement-ideas skills?
- Log directory paths consistent across both watchers?
- Codebase hint mappings identical in both skills?
- No hardcoded personal paths anywhere?

**Linus 5-Layer Analysis (Whole Feature):**
1. **Data Structure Analysis**:
   - Core data flows cleanly: Todoist → MCP → Claude → summaries/code → git/Todoist
   - No unnecessary transformations or copying
   - Separation: read-only exploration vs write implementation
2. **Special Case Identification**:
   - Sparse ideas → Needs Input (valid - different workflow)
   - Concurrent watchers → separate locks (valid - resource management)
   - No artificial special cases from bad design
3. **Complexity Review**:
   - Overall architecture: simple pipeline with clear stages
   - Each component focused and minimal
   - Complexity justified by requirements (automation + safety)
4. **Destructive Analysis**:
   - Non-destructive to existing Todoist data (only adds/moves)
   - Non-destructive to codebase (feature branches only)
   - No breaking changes to existing workflows
5. **Practicality Verification**:
   - Solves real problem (idea backlog processing)
   - Complexity matches scope (single-user automation)
   - Production-ready (error handling, logging, safety)

**Taste Score:** Good taste

**Functional Programming Verification:**
- Pure functions used where applicable (command building, status checking)?
- Clear separation: functional core (logic) vs imperative shell (I/O)?
- No side effects in data transformation functions?

**Gate:**
- If issues found: Create fix tasks, output `<review-issues-found/>`
- If clean: Mark [x], commit "docs: US-REVIEW-FINAL complete", output `<review-passed/>`

---

## Non-Goals

- **Linux/Windows automation** (v1.0 is macOS only - launchd specific)
  - Linux: systemd timers or cron (community contribution)
  - Windows: Task Scheduler (community contribution)
- **Remote git push** (all work stays local, user pushes manually when ready)
- **Multi-user support** (single-user automation for v1.0)
- **Memory database integration** (optional, referenced but not required)
- **Email integration** (Todoist only for v1.0)
- **Slack/Discord notifications** (Todoist comments only)
- **Web dashboard** (command-line only)
- **Ralph script distribution** (reference gist URL, don't duplicate)

## Technical Considerations

### Existing Files
- `.claude/skills/` directory structure already exists
- `tools/` directory exists with various helpers
- `scratch/ideas/` directory for exploration summaries
- Git repository with existing branches and commits

### Dependencies
- **Claude Code CLI**: Must be authenticated (`claude auth login`)
- **Todoist MCP**: Installed via `claude mcp add --transport http todoist https://ai.todoist.net/mcp`
- **Python 3.8+**: System Python or virtualenv
- **macOS launchd**: Built-in on macOS 10.10+

### Platform Notes
- **macOS**: Full support with launchd
- **Linux**: Requires systemd or cron adaptation (not included in v1.0)
- **Windows**: Requires Task Scheduler adaptation (not included in v1.0)

### Safety Constraints
- **Git operations**: No push, no force, no reset --hard (local only)
- **Bash commands**: Whitelist only (no arbitrary shell execution)
- **Concurrent execution**: Separate lock files for plan vs implement watchers
- **Timeouts**: 10 min (plan), 20 min (implement) to prevent runaway processes

### Known Limitations
- **Skills in headless mode**: `/plan-ideas` syntax doesn't work with `claude -p` - must pipe SKILL.md as prompt
- **MCP authentication**: OAuth flow requires browser - one-time setup
- **launchd permissions**: Requires user session context (gui/$(id -u))

## Post-Build Verification

After completing all sprints, verify the system works end-to-end:

1. **Todoist Structure**
   - [ ] Project "AI-Inbox" exists with 5 sections (New, Planned, Needs Input, Implement, Done)
   - [ ] Section IDs recorded and updated in skills

2. **Skills Installed**
   - [ ] `.claude/skills/plan-ideas/SKILL.md` exists
   - [ ] `.claude/skills/implement-ideas/SKILL.md` exists
   - [ ] Both skills use correct Todoist IDs (no {{VARIABLES}} remaining)

3. **Automation Running**
   - [ ] `launchctl list | grep plan-ideas` shows loaded service
   - [ ] `launchctl list | grep implement-ideas` shows loaded service
   - [ ] Log files exist and show recent runs

4. **End-to-End Test**
   - [ ] Create test idea in "New" section
   - [ ] Wait ~15 min, verify task in "Planned" with summary
   - [ ] Move to "Implement" section
   - [ ] Wait ~30 min, verify task in "Done" with code committed

5. **Helpers Work**
   - [ ] `python3 tools/todoist_check.py` shows connection OK
   - [ ] `bash tools/watcher_status.sh` shows both watchers running
   - [ ] Logs readable and informative

## Maintenance

### Updating Todoist IDs
If you recreate the Todoist project or sections:
1. Get new IDs: `find-projects`, `find-sections` MCP tools
2. Update: `.claude/skills/plan-ideas/SKILL.md`
3. Update: `.claude/skills/implement-ideas/SKILL.md`
4. Restart watchers: `launchctl kickstart -k gui/$(id -u)/com.plan-ideas.watcher`

### Viewing Logs
- Plan watcher: `tail -f {{LOG_DIR}}/watcher.log`
- Implement watcher: `tail -f {{LOG_DIR}}/implement-watcher.log`
- launchd errors: `tail -f {{LOG_DIR}}/*-launchd.err`

### Stopping Automation
```bash
launchctl bootout gui/$(id -u)/com.plan-ideas.watcher
launchctl bootout gui/$(id -u)/com.implement-ideas.watcher
```

### Re-enabling After Stop
```bash
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.plan-ideas.watcher.plist
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.implement-ideas.watcher.plist
```

### Troubleshooting
- **Watcher not running**: Check `launchctl list | grep -E "plan|implement"`
- **No tasks processed**: Check log files for errors
- **MCP not working**: Verify `cat ~/.claude/mcp-servers.json | grep todoist`
- **Skills not found**: Verify files in `.claude/skills/*/SKILL.md`

## Changelog

### 1.0.0 (2026-02-16)
- Initial PRD for AI Inbox automation
- macOS-only (launchd) with Linux/Windows community contribution path
- Plan-ideas skill: Explore feasibility, post summaries
- Implement-ideas skill: TDD implementation with feature branches
- Background automation via launchd (15 min plan, 30 min implement)
- Helper scripts for status checking and debugging
- Documentation: CUSTOMIZE.md, architecture, launchd guide
