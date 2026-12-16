# Lesson 21: Collaboration & Code Review

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 7: Version Control](../README.md#part-7-version-control) › **Lesson 21 of 26**

[⬅️ Previous: Branching & merging](02_branching_merging.md) · [Next: Advanced Git ➡️](04_advanced_git.md)

---
<!-- nav:end -->

## Overview
Git becomes a team tool when you add a **remote** and a **review process**. For research analysts, the goal is not ceremony: it is to make analyses reproducible, reviewable, and safe to change.

This lesson covers remotes, pull requests, code review, and the collaboration habits that matter most in GitHub, Azure DevOps, and Microsoft Fabric.

---

## 1. Remotes
A **remote** is a named URL for another copy of the repository.

```bash
# Clone an existing repository
git clone https://github.com/org/project.git
cd project

# Inspect remotes
git remote -v

# Add a remote to an existing local repo
git remote add origin https://github.com/org/project.git

# Rename a remote
git remote rename origin upstream
```

`origin` is just a conventional name for "the main remote"; it is not special.

### Fetch vs. pull
| Command | What it does |
| --- | --- |
| `git fetch origin` | Downloads new commits and updates `origin/main`, does not touch your working tree |
| `git pull --ff-only` | Fetches and fast-forwards your branch; fails instead of creating an unexpected merge |
| `git pull --rebase` | Fetches and replays your local commits on top of the remote branch |

Prefer `git pull --ff-only` or `git pull --rebase` for a clean history. Plain `git pull` may create merge commits you did not intend.

### Push
```bash
git push origin main
git push -u origin feature/bayesian-model   # set upstream
```

### The "rejected push"
If the remote has commits you do not have, Git rejects the push:

```text
! [rejected] main -> main (fetch first)
```

This is a safety feature, not an error to bypass. Fetch and integrate first:

```bash
git pull --ff-only
git push
```

Never use `git push --force` on a shared branch. `--force-with-lease` is the safer variant for your own feature branch after a rebase.

---

## 2. Pull requests (PRs)
A **pull request** (GitHub/Bitbucket) or **pull request/PR** (Azure DevOps) asks the team to review and merge a branch.

### The flow
1. **Branch** from an up-to-date `main`.
2. **Commit** small, coherent changes.
3. **Push** the branch.
4. **Open a PR** with a clear title and description.
5. **Review** and address comments.
6. **Merge** after checks pass.
7. **Delete** the source branch.

### A good PR description
```markdown
## What changed
- Replaced the row-wise census join with a vectorized pandas merge.
- Added validation for missing county codes.

## Why
The old join took 40 minutes and silently dropped unmatched rows.

## How to verify
- `pytest tests/test_census.py`
- Row counts match the previous gold table for 2023.

## Notes
No schema changes; downstream Power BI model is unaffected.
```

The description is for the reviewer and for your future self.

### Small PRs
A 2,000-line PR will not be reviewed well. Aim for changes a reviewer can understand in 15–30 minutes. Split refactoring from behavior changes.

---

## 3. Code review for analysts
Review is not only about syntax. For analysis code, check:

| Area | Questions |
| --- | --- |
| Correctness | Does the join preserve the intended rows? Are filters applied before or after aggregation, and is that intended? |
| Data leakage | Is preprocessing fitted only on training data? Are future rows used to predict the past? |
| Reproducibility | Are seeds set? Are inputs pinned by path/version? |
| Missing data | How are nulls handled, and is that visible? |
| Time zones | Are timestamps stored in UTC and converted only for display? |
| Performance | Is a Python row loop scanning millions of rows? |
| Security | Any hard-coded credentials or personal data? |
| Tests | Does a test fail if the logic breaks? |
| Documentation | Can someone else run this? |

### Review etiquette
- Comment on the code, not the person.
- Distinguish blocking issues from suggestions ("nit:").
- Ask questions instead of issuing commands.
- Approve when it is good enough, not perfect.

---

## 4. Best practices that prevent pain
### Commit size
One logical change per commit. Do not mix a formatter run, a bug fix, and a new feature.

### Keep `main` releasable
`main` should always run. Do risky work on branches and merge only after checks pass.

### Protect secrets
Never commit:

- API keys, passwords, connection strings;
- `.env` files;
- personal or patient-level data;
- large raw datasets (use OneLake, a database, or a data catalog).

```text
# .gitignore
.env
.env.*
data/raw/
*.pem
*.key
```

### Write runnable documentation
A `README.md` should state:

- what the project does;
- how to install dependencies;
- how to run the analysis and tests;
- where the data comes from;
- who owns it.

### Pin dependencies
Use `requirements.txt`, `pyproject.toml` + `uv.lock`, or a Fabric Environment. "Works on my machine" is not reproducibility.

---

## 5. GitHub, Azure DevOps, and Fabric
| Platform | Strengths | Notes for analysts |
| --- | --- | --- |
| **GitHub** | Largest ecosystem, Actions, Codespaces | Great for open research and small teams |
| **Azure DevOps** | Boards, Pipelines, enterprise permissions | Common in Microsoft-centric organizations |
| **Fabric Git integration** | Syncs workspace items to a repo | Item definitions only; data stays in OneLake |

### Fabric Git integration workflow
1. Create a **feature workspace**.
2. Connect it to a **feature branch** in Azure DevOps/GitHub.
3. Develop notebooks and semantic models there.
4. Commit changes from the workspace.
5. Open a PR; reviewers see the item definitions as files.
6. Merge to `main`.
7. Update the production workspace from `main`.

### What does not sync
- Data in Lakehouse `Files/` and `Tables/`;
- secrets and credentials;
- some runtime/session state;
- unsupported item types (check current Fabric documentation).

Treat Fabric Git integration as **source control for definitions**, not as a backup for data.

---

## 6. R → collaboration map
| Goal | R ecosystem | Git/Python ecosystem |
| --- | --- | --- |
| Host a repository | GitHub, GitLab, Azure DevOps | Same platforms |
| Review code | PR/MR | PR/MR |
| Run checks | GitHub Actions, Azure Pipelines | Same; `pytest`, `ruff`, `mypy` |
| Share a report | R Markdown + PR | Quarto + PR (Lesson 23) |
| Environment | `renv::snapshot()` | `uv.lock`, `requirements.txt`, Fabric Environment |
| Workspace sync | Posit Connect / RStudio Server | Fabric Git integration |

---

## 7. Continuous integration for analysts
A minimal CI job runs the same checks you run locally:

```yaml
# .github/workflows/ci.yml
name: ci

on:
  pull_request:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt
      - run: pip install -r requirements-optional.txt
      - run: pytest -q
      - run: ruff check .
```

CI turns "it worked on my laptop" into a verifiable claim.

---

## 🏆 Challenge Exercise: The Team Simulation
1. Create a local repository with a `README.md`.
2. Create a branch `readme-update` and add a "Contributors" section.
3. Switch to `main` and make a **different** change to the same lines.
4. Merge `readme-update` into `main` and resolve the conflict.
5. Push both branches to a personal GitHub/Azure DevOps repository.
6. Open a pull request, review your own diff, and merge it.
7. **Azure DevOps bonus:** add a branch policy requiring a reviewer.
8. **Fabric bonus:** describe which workspace items would sync and which would not if this repository were connected to a Fabric workspace.

---

<!-- footer-nav:start -->
[⬅️ Previous: Branching & merging](02_branching_merging.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Advanced Git ➡️](04_advanced_git.md)
<!-- footer-nav:end -->
