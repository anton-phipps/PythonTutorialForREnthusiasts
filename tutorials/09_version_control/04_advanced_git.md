# Lesson 22: Advanced Git for Analysts

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 7: Version Control](../README.md#part-7-version-control) › **Lesson 22 of 26**

[⬅️ Previous: Collaboration & code review](03_collaboration.md) · [Next: Reproducible reporting with Quarto ➡️](../10_sharing/01_quarto.md)

---
<!-- nav:end -->

## Overview
This lesson covers the tools you reach for when the simple workflow is not enough: stashing interruptions, rewriting local history, undoing published changes, finding the commit that broke the build, and tagging a reproducible release.

Use these commands deliberately. Most are safe; a few rewrite history, and those require care.

---

## 1. Stashing work in progress
`git stash` saves uncommitted changes and cleans the working tree, so you can switch tasks without committing half-finished code.

```bash
git stash push -m "WIP: county join refactor"
git switch production
# fix the urgent bug
git switch feature/county-join
git stash list
git stash pop           # apply and drop the most recent stash
```

| Command | Effect |
| --- | --- |
| `git stash` | Save tracked changes (and staged changes) |
| `git stash push -m "msg"` | Save with a description |
| `git stash -u` | Include untracked files |
| `git stash list` | Show saved stashes |
| `git stash show -p stash@{0}` | Inspect a stash |
| `git stash apply stash@{0}` | Apply but keep the stash |
| `git stash pop` | Apply and drop the stash |
| `git stash drop stash@{0}` | Delete a stash |
| `git stash branch <name>` | Create a branch from a stash |

Stashes are local and easy to forget. For anything longer than an afternoon, commit to a WIP branch instead.

---

## 2. Amending and rewriting local commits
### Amend the last commit
```bash
git add forgotten_file.py
git commit --amend --no-edit          # keep the message
git commit --amend -m "Better message"  # change the message
```

Amending creates a **new commit ID**. Only amend commits that have not been pushed to a shared branch.

### Interactive rebase
```
git rebase -i HEAD~3
```

In the editor you can:

| Action | Meaning |
| --- | --- |
| `pick` | Keep the commit |
| `reword` | Change the message |
| `edit` | Stop to amend the commit |
| `squash` | Combine into the previous commit, edit the message |
| `fixup` | Combine into the previous commit, discard this message |
| `drop` | Remove the commit |

Use interactive rebase to clean up a messy feature branch **before** opening a PR.

### Rebase onto the latest `main`
```bash
git fetch origin
git switch feature/my-work
git rebase origin/main
```

**Golden rule:** never rebase a branch that others have pulled. Rebase your own unpublished work; merge shared branches.

---

## 3. Undoing changes
| Command | Scope | Safe on shared branches? |
| --- | --- | --- |
| `git restore <file>` | Discard uncommitted edits | Yes (local only) |
| `git restore --staged <file>` | Unstage | Yes (local only) |
| `git revert <commit>` | Create a new inverse commit | **Yes** |
| `git reset --soft <commit>` | Move the branch, keep changes staged | Local only |
| `git reset --mixed <commit>` | Move the branch, keep changes unstaged | Local only |
| `git reset --hard <commit>` | Move the branch, discard changes | **Dangerous** |

### Revert a published commit
```bash
git revert <commit>
git push
```

Revert preserves history, so it is the correct way to undo something already on `main`.

### Recover a bad local reset
`git reflog` records where `HEAD` has been:

```bash
git reflog
git reset --hard HEAD@{2}
```

Reflog entries are kept for about 30 days by default. This is the safety net for mistakes that have not been garbage-collected.

---

## 4. Finding the commit that broke things
### `git blame`
```bash
git blame -L 40,60 src/cleaning.py
```

`blame` shows the last commit that touched each line. It is for finding context (the PR, ticket, and author), not for assigning fault.

### `git bisect`
`bisect` performs a binary search over commits.

```bash
git bisect start
git bisect bad                 # current commit is broken
git bisect good v1.2.0         # known good tag/commit
# Git checks out a middle commit; run your test:
pytest tests/test_pipeline.py
git bisect good                # or: git bisect bad
# repeat until Git identifies the first bad commit
git bisect reset
```

Automate it with a script that exits `0` for good and `1` for bad:

```bash
git bisect run pytest -q tests/test_pipeline.py
```

With 100 commits, bisect needs about 7 tests instead of 100.

### `git log` search
```bash
git log --oneline --grep="county"
git log -S "pd.to_numeric" --oneline      # commits that changed the number of occurrences
git log -p -- src/cleaning.py
```

---

## 5. Cherry-picking
Apply one specific commit to your current branch:

```bash
git cherry-pick <commit>
```

This is useful when a bug fix landed on another branch and you need it now, without merging unrelated work.

```bash
# If there is a conflict:
#   edit the files, then
git add <file>
git cherry-pick --continue
```

Cherry-picking duplicates the change under a new commit ID. If you later merge the original branch, Git usually recognizes the duplicate content, but not always. Prefer merging when possible.

---

## 6. Tags and reproducible releases
A **tag** is a permanent label for a commit, commonly used for releases or report snapshots.

```bash
# Annotated tag (recommended; stores author, date, message)
git tag -a v1.0.0 -m "Code used for the June 2024 report"

# List tags
git tag

# Push a tag
git push origin v1.0.0

# Push all tags
git push --tags

# Check out the code at a tag (detached HEAD)
git switch --detach v1.0.0
```

Semantic versioning is a useful convention: `MAJOR.MINOR.PATCH`.

| Change | Version bump |
| --- | --- |
| Breaking change to the analysis interface | MAJOR |
| New analysis or feature, backward compatible | MINOR |
| Bug fix or documentation | PATCH |

For a research report, tag the exact commit and record the tag in the report, alongside the data snapshot and environment.

---

## 7. Worktrees
A **worktree** lets you check out another branch in a separate directory without cloning the repository again.

```bash
git worktree add ../project-hotfix hotfix/prod-bug
cd ../project-hotfix
# work, commit, then remove
cd ../project
git worktree remove ../project-hotfix
```

This is ideal when you need to run a long notebook on one branch while editing another, or when a production fix cannot wait.

---

## 8. Configuration that pays off
```bash
# Better conflict context
git config --global merge.conflictstyle zdiff3

# Reuse recorded conflict resolutions
git config --global rerere.enabled true

# Auto-correct mistyped commands
git config --global help.autocorrect 10

# Sensible pull behavior
git config --global pull.ff only

# Sign commits (if your organization requires it)
git config --global commit.gpgsign true
```

### Aliases
```bash
git config --global alias.lg "log --oneline --graph --decorate --all"
git config --global alias.st "status --short --branch"
git config --global alias.last "show --stat --oneline HEAD"
```

---

## 9. Git internals in one page
Git is a content-addressed key-value store.

| Object | Stores |
| --- | --- |
| **Blob** | File content |
| **Tree** | Directory listing: names → blobs/trees |
| **Commit** | Tree hash, parent commit(s), author, committer, message |
| **Tag** | Annotated tag object pointing to a commit |

Every object is named by a hash of its content. If one byte changes, the hash changes, which is why history is tamper-evident.

```bash
git cat-file -t HEAD       # commit
git cat-file -p HEAD       # show the commit object
git rev-parse HEAD         # full hash
```

Modern Git uses SHA-256 in some configurations, but the principle is the same.

---

## 10. Advanced Git in a Fabric/Azure DevOps context
| Need | Command or practice |
| --- | --- |
| Isolate a risky notebook change | Feature branch + feature workspace |
| Fix production during an experiment | `git stash` or a second worktree |
| Undo a bad merge on `main` | `git revert -m 1 <merge-commit>` |
| Tag a released report | Annotated tag + note the data snapshot |
| Find a regression across many commits | `git bisect run` with a notebook/pytest check |
| Keep a clean PR | Interactive rebase before review |

Fabric syncs item definitions on commit. Treat a workspace commit like any other commit: small, reviewed, and never containing secrets.

---

## 🏆 Challenge Exercise: The Rescue Mission
1. In a scratch repository, create 10 commits that append one line to `log.txt`.
2. Introduce a deliberate failure in commit 6 (for example, a script that raises).
3. Use `git bisect` to identify commit 6.
4. Use `git revert` to undo it, then confirm the script runs.
5. Create a tag `v0.1.0` on the fixed commit.
6. **Bonus:** use `git reflog` to recover a commit after a `git reset --hard`.
7. **Bonus:** use `git worktree` to check out an old tag in a separate directory while keeping your current branch intact.

---

<!-- footer-nav:start -->
[⬅️ Previous: Collaboration & code review](03_collaboration.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Reproducible reporting with Quarto ➡️](../10_sharing/01_quarto.md)
<!-- footer-nav:end -->
