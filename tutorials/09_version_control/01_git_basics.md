# Lesson 19: Git Fundamentals for Analysts

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 7: Version Control](../README.md#part-7-version-control) › **Lesson 19 of 26**

[⬅️ Previous: Local user interfaces](../08_advanced_topics/04_local_ui.md) · [Next: Branching & merging ➡️](02_branching_merging.md)

---
<!-- nav:end -->

## Overview
Your analysis code is a laboratory notebook, and Git is the version-control system that keeps that notebook honest. It lets you experiment without fear, see exactly what changed, and return to a known-good state when something breaks.

If your folder currently contains `analysis_final.R`, `analysis_final_v2.R`, and `analysis_REAL_final.R`, Git replaces that mess with a single tracked history.

> **Fabric note:** Fabric **Git integration** connects a workspace to an Azure DevOps or GitHub repository. Workspace items (notebooks, Lakehouses, semantic models, pipelines) are serialized to files and synced. You still need to understand local Git to use it well.

---

## 1. What Git actually does
Git is a **distributed** version-control system. Every clone contains the full history, so you can commit, branch, and inspect history offline.

| Concept | What it stores |
| --- | --- |
| Repository | The hidden `.git/` directory with all history |
| Commit | An immutable snapshot plus metadata (author, time, message, parent) |
| Branch | A movable pointer to a commit |
| HEAD | A pointer to your current branch/commit |
| Remote | Another copy of the repository (GitHub, Azure DevOps, OneLake-adjacent repos) |
| Working tree | The files you see and edit |

### The mental model: R tooling → Git
| Task | R / RStudio | Git |
| --- | --- | --- |
| Start tracking a project | `usethis::use_git()` | `git init` |
| See what changed | RStudio Git pane | `git status`, `git diff` |
| Save a snapshot | RStudio "Commit" button | `git add` + `git commit` |
| View history | RStudio History | `git log` |
| Undo an edit | RStudio "Discard changes" | `git restore <file>` |
| Connect to a server | New Git remote in RStudio | `git remote add origin <url>` |

---

## 2. Configuration
Git stamps every commit with an author. Set this once per machine.

```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# See what is configured
git config --list --show-origin
```

Useful defaults:

```bash
# Use 'main' as the default branch name for new repositories
git config --global init.defaultBranch main

# Prefer a clear, consistent editor
git config --global core.editor "code --wait"

# Normalize line endings across Windows/macOS/Linux
git config --global core.autocrlf input
```

> **Do not** commit personal access tokens. Configure a credential helper instead (`git credential-manager`, the macOS Keychain, or SSH keys).

---

## 3. The three-stage workflow
Git has three places a change can live:

```text
 Working tree            Staging area (index)          Repository
 (your edits)            (what will be committed)      (commits)
      |                          |                         |
      |        git add           |                         |
      +------------------------->|                         |
      |                          |      git commit         |
      |                          +------------------------>|
      |                                                    |
      |<------------------- git restore -------------------|
      |                     git switch                     |
```

1. **Working tree** — files on disk.
2. **Staging area** — the exact changes you intend to include in the next commit.
3. **Repository** — durable history.

The staging area is what lets you commit *part* of your work. In RStudio this is the "Staged" checkbox; on the command line it is `git add`.

### Step 1: initialize
```bash
mkdir census-analysis
cd census-analysis
git init
```

### Step 2: inspect
```bash
git status
git diff            # unstaged changes
git diff --staged   # staged changes
```

Red = unstaged/modified. Green = staged.

### Step 3: stage
```bash
# Stage one file
git add analysis.py

# Stage everything under the current directory
git add .

# Stage part of a file, interactively
git add -p analysis.py
```

### Step 4: commit
```bash
git commit -m "Add initial census cleaning script"
```

A good commit is one logical change. Commit messages should explain **why**, in the imperative mood:

- Bad: `update`, `fix`, `stuff`
- Good: `Handle missing county codes in census join`
- Good: `Use Polars lazy scan for the 2024 extract`

### Step 5: inspect history
```bash
git log --oneline --graph --decorate --all
git show <commit>
git log -p -- analysis.py
```

---

## 4. Commits are local; pushing is separate
A commit writes to `.git/` **on your machine only**. It is not a backup until you push to a remote.

| Action | Scope |
| --- | --- |
| `git add`, `git commit` | Local |
| `git push` | Sends commits to a remote |
| `git pull` | Fetches and integrates remote commits |

**Rule of thumb:** commit often for yourself, push at least daily for the team.

---

## 5. Ignoring files with `.gitignore`
Never commit credentials, large raw data, or generated artifacts. `.gitignore` uses glob patterns.

```text
# Python
__pycache__/
*.py[cod]
.venv/
.ipynb_checkpoints/

# Local data (keep small fixtures if you need them in tests)
data/raw/
*.parquet
*.csv
!data/sample/*.csv

# Secrets and local configuration
.env
.env.*
.streamlit/secrets.toml

# Notebook output and build artifacts
*.html
!reports/*.html
dist/
build/
*.egg-info/

# OS files
.DS_Store
Thumbs.db
```

Notes:

- Patterns without a slash match at any depth; a leading slash anchors to the repository root.
- `!` re-includes a path that an earlier pattern excluded.
- `.gitignore` does not untrack files already committed. Use `git rm --cached <file>`.
- Every language has a canonical template: search for "gitignore Python" or use `gitignore.io`.

### Check what would be committed
```bash
git status --short
git check-ignore -v data/raw/census.csv
```

---

## 6. Undoing things safely
| Situation | Command | Effect |
| --- | --- | --- |
| Discard unstaged edits in a file | `git restore analysis.py` | Working tree returns to HEAD |
| Unstage a file, keep edits | `git restore --staged analysis.py` | Removes it from the index |
| Fix the last commit message | `git commit --amend -m "Better message"` | Rewrites the last *local* commit |
| Add a forgotten file to the last commit | `git add file.py && git commit --amend --no-edit` | Rewrites the last *local* commit |
| Undo a pushed commit | `git revert <commit>` | Creates a new inverse commit (safe on shared branches) |

`git checkout -- <file>` still works but is ambiguous; prefer `git restore`.

**Golden rule:** do not amend, rebase, or `reset` commits that other people have already pulled.

---

## 7. Common R → Git workflow map
| Goal | RStudio | Command line |
| --- | --- | --- |
| Initialize | New Project → Git | `git init` |
| Stage all | Stage checkbox | `git add .` |
| Commit | Commit button + message | `git commit -m "..."` |
| See changes | Diff pane | `git diff` |
| Discard file changes | Discard | `git restore <file>` |
| History | History tab | `git log --oneline` |
| New branch | New Branch button | `git switch -c <name>` |
| Push | Push | `git push` |
| Pull | Pull | `git pull --ff-only` |

The RStudio buttons run these commands for you. Knowing the commands makes you effective in Fabric, VS Code, CI, and on a server.

---

## 8. Git in Microsoft Fabric
Fabric **Git integration** is a workspace-level feature:

1. Open the workspace → **Workspace settings** → **Git integration**.
2. Connect to **Azure DevOps** or **GitHub**.
3. Choose the repository, branch, and folder.
4. Commit workspace changes, or update the workspace from the repo.

| Concern | Recommendation |
| --- | --- |
| What syncs | Supported item definitions (notebooks, Lakehouses metadata, semantic models, pipelines, environments) |
| What does not sync | Data files in OneLake, secrets, some runtime state |
| Branching | Use a **feature workspace** connected to a feature branch, then a PR into `main` |
| Conflicts | Resolve in the Fabric UI or in Git; commit small changes often |
| Secrets | Never store tokens in item definitions; use Key Vault or workspace identity |

This is why local Git fluency matters: the same branching and review habits apply, but the "files" are item definitions managed by Fabric.

---

## 🏆 Challenge Exercise: Your First Repository
1. Create a new folder and run `git init`.
2. Add a `.gitignore` covering `.venv/`, `__pycache__/`, `.env`, and `*.csv`.
3. Create `hello.py` containing `print("Hello Git")`.
4. Stage and commit it as `Add hello script`.
5. Change the message to `print("Hello version control")`.
6. Run `git status` and `git diff`, then stage and commit.
7. Run `git log --oneline --graph`.
8. **Bonus:** create `data/raw/sample.csv`, confirm `git status` ignores it, then force-add it with `git add -f` and explain why that is usually a mistake.

---

<!-- footer-nav:start -->
[⬅️ Previous: Local user interfaces](../08_advanced_topics/04_local_ui.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Branching & merging ➡️](02_branching_merging.md)
<!-- footer-nav:end -->
