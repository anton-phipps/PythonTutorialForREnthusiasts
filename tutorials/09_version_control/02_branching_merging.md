# Lesson 20: Branching and Merging

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 7: Version Control](../README.md#part-7-version-control) › **Lesson 20 of 26**

[⬅️ Previous: Git fundamentals](01_git_basics.md) · [Next: Collaboration & code review ➡️](03_collaboration.md)

---
<!-- nav:end -->

## Overview
A **branch** is a movable pointer to a commit. Creating one is instant and cheap, so branches are the normal way to isolate work: a new model, a risky refactor, a bug fix, or an experiment you may throw away.

The branch you commit to does not change *what* the work is; it changes *where the history lives* until you merge it.

---

## 1. Why branch?
### Scenario: the risky experiment
You have a working crop-yield model on `main`. You want to try gradient boosting. If you edit `main` directly and the experiment fails, you have to reconstruct the working model from memory.

With a branch:

```bash
git switch -c experiment-gradient-boosting
# edit, commit, test
git switch main          # working model is untouched
```

If the experiment fails, delete the branch. If it succeeds, merge it.

### Scenario: the urgent fix
You are halfway through a visualization refactor when a client reports a broken data-cleaning step. You do not want to commit half-finished plotting code.

```bash
git stash                          # park current edits
git switch -c fix-county-join
# fix, test, commit
git switch main
git merge --no-ff fix-county-join
git push
git switch feature-new-plots
git stash pop                      # resume exactly where you left off
```

---

## 2. Core branch commands
| Task | Modern command | Older command |
| --- | --- | --- |
| List local branches | `git branch` | — |
| List all branches | `git branch -a` | — |
| Create a branch | `git branch <name>` | — |
| Create and switch | `git switch -c <name>` | `git checkout -b <name>` |
| Switch branch | `git switch <name>` | `git checkout <name>` |
| Rename current branch | `git branch -m <new>` | — |
| Delete merged branch | `git branch -d <name>` | — |
| Force-delete unmerged | `git branch -D <name>` | — |
| See merged branches | `git branch --merged main` | — |

`git switch` and `git restore` were introduced to separate "change branches" from "change files"; `git checkout` still does both, which is why it is easy to misuse.

### Naming conventions
Use a short prefix that communicates intent:

```text
feature/polars-pipeline
fix/county-join
experiment/gradient-boosting
docs/fabric-setup
```

Team-specific patterns such as `initials/task-description` are fine; consistency matters more than the exact scheme.

---

## 3. A complete branching workflow
```bash
# 1. Start from an up-to-date main
git switch main
git pull --ff-only

# 2. Create a feature branch
git switch -c feature/bayesian-model

# 3. Work and commit in small steps
git add model.py
git commit -m "Add Bayesian model skeleton"
git add tests/test_model.py
git commit -m "Add prior predictive test"

# 4. Push the branch so others can see it
git push -u origin feature/bayesian-model

# 5. Open a pull request (Lesson 21)
```

`-u` (or `--set-upstream`) links the local branch to the remote branch, so later `git push` and `git pull` need no arguments.

---

## 4. Merging
Merging integrates another branch into the current one.

```bash
git switch main
git pull --ff-only
git merge feature/bayesian-model
```

### Fast-forward vs. merge commit
| Situation | Result |
| --- | --- |
| `main` has not moved since the branch was created | **Fast-forward**: `main` simply moves forward |
| `main` has new commits | **Three-way merge**: Git creates a merge commit with two parents |
| You pass `--no-ff` | Always create a merge commit, preserving the branch shape |

```bash
# Preserve an explicit record that a feature branch existed
git merge --no-ff feature/bayesian-model -m "Merge Bayesian model experiment"
```

`--no-ff` is common on teams that want each feature visible as a distinct unit in history.

### Abort a merge
```bash
git merge --abort
```

---

## 5. Merge conflicts
A conflict happens when both branches change the **same lines** of the same file, or when one deletes a file the other modifies. Git stops and asks you to decide.

```text
<<<<<<< HEAD
year = int(row[0])
=======
year = pd.to_numeric(row[0], errors="coerce")
>>>>>>> feature/polars-pipeline
```

### Resolve step by step
1. **Do not panic.** A conflict is a request for a decision, not a corrupt repository.
2. **Talk to the other author** if the intent is unclear.
3. **Edit the file** to the correct final content and delete the markers (`<<<<<<<`, `=======`, `>>>>>>>`).
4. **Stage the resolution:** `git add <file>`.
5. **Finish:** `git commit` (Git pre-fills a merge message) or `git merge --continue`.
6. **Verify:** run the tests before pushing.

```bash
git status                 # lists conflicted paths
git diff --name-only --diff-filter=U
```

### Useful conflict tools
```bash
git config --global merge.conflictstyle zdiff3   # shows the common ancestor
git mergetool                                    # open a 3-way merge tool
```

VS Code, JetBrains, and RStudio all provide visual conflict editors.

---

## 6. Keeping a branch current
Long-lived branches drift. Two options:

### Merge `main` into your branch
```bash
git switch feature/bayesian-model
git merge main
```
This adds a merge commit but never rewrites published history.

### Rebase onto `main`
```bash
git switch feature/bayesian-model
git fetch origin
git rebase origin/main
```

Rebase replays your commits on top of the latest `main`, producing a linear history. It rewrites commit IDs.

**Golden rule:** never rebase a branch that others have pulled. Rebase your own feature branch; merge shared branches.

### Resolve rebase conflicts
```bash
# edit the conflicted files, then:
git add <file>
git rebase --continue

# or bail out entirely:
git rebase --abort
```

---

## 7. Branching in Azure DevOps, GitHub, and Fabric
| Platform | Typical flow |
| --- | --- |
| **GitHub** | Feature branch → Pull Request → review → squash/merge into `main` |
| **Azure DevOps** | Feature branch → Pull Request → branch policies (build, reviewer) → merge |
| **Fabric** | Feature workspace connected to a feature branch → PR → merge → update workspace |

Branch policies worth enabling:

- Require a pull request before merging to `main`.
- Require at least one reviewer.
- Require a successful build/test check.
- Require the branch to be up to date before merging.
- Delete the source branch after merge.

### Fabric-specific note
Fabric Git integration syncs **item definitions**, not data. A feature workspace gives you an isolated place to change notebooks and semantic models without disturbing the production workspace. Merge the branch, then update the production workspace from `main`.

---

## 8. R → Git branch map
| Goal | RStudio | Command line |
| --- | --- | --- |
| New branch | New Branch button | `git switch -c <name>` |
| Switch branch | Branch dropdown | `git switch <name>` |
| Merge | Merge into current | `git merge <name>` |
| Delete branch | Delete button | `git branch -d <name>` |
| Resolve conflict | Conflict editor | Edit, `git add`, `git commit` |

---

## 🏆 Challenge Exercise: Branching Out
1. In your Lesson 19 repository, create `feature-greeting` with `git switch -c`.
2. Add `greet.py` that asks for a name and prints a greeting. Commit it.
3. Switch back to `main`. Confirm `greet.py` is not present.
4. Add a different file on `main` and commit it.
5. Merge `feature-greeting` into `main` with `--no-ff`.
6. Inspect the graph with `git log --oneline --graph --all`.
7. **Conflict drill:** create two branches that edit the same line of `greet.py`, merge one, then merge the other, and resolve the conflict.
8. **Bonus:** repeat the exercise using `git rebase` instead of `git merge` and compare the history.

---

<!-- footer-nav:start -->
[⬅️ Previous: Git fundamentals](01_git_basics.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Collaboration & code review ➡️](03_collaboration.md)
<!-- footer-nav:end -->
