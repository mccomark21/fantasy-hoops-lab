# Environment gaps

Dated observations of what the repo did not have. Each item names the date of the observation.

| Date | Observation | Source |
|---|---|---|
| 2026-10-21 | The repo had no `CODING_STANDARDS.md` and no `CONTRIBUTING` file. | Audit of #42 |
| 2026-10-21 | PR #54 had 0 CI checks. The tests ran only on the local machine (323 passed). | Audit of #42, PR #54 |
| 2026-10-21 | `.claude/` held only an empty `worktrees/` folder. | Audit of #42 |
| 2026-10-21 | The repo had no agent docs (no `docs/agents/`). The `/ship-it` convention lived only in the owner's global skills, outside the repo. | Audit of #42 |

## Effects

- With no CI checks, a reviewer of PR #54 had no automatic test result. See [Owner merges PR #54](decision-owner-merges-pr-54.md).
- With no agent docs in the repo, the #42 build agents may not have known the `/ship-it` close-out. They did not follow it. See [Ticket workflow](ticket-workflow.md).

## Update on 2026-10-21

- The owner approved a CI workflow and a CODING_STANDARDS.md (issue #55, PR #56, branch `chore/ci-and-standards`). On 2026-10-21, the `pytest` check on PR #56 passed (run 39612852735). The owner merges PR #56.
- In CI, 6 tests in `tests/draft/test_team_builder.py` skip, because git does not track `data/schedule.csv` or the projections file. See the Decision comment on #55.
- The owner did not choose the weekly wiki lint schedule on 2026-10-21.
- When PR #56 merges, the "no CI checks" and "no CODING_STANDARDS.md" gaps above are superseded.
- On 2026-10-21, the owner merged PR #56 (`mccomark21/fantasy-hoops-lab@0f485ab`). This supersedes the "no CI checks" and "no CODING_STANDARDS.md" gaps above. On 2026-10-21, the first push runs on main waited about 1 minute in the queue and then passed.
- On 2026-10-21, agent worktrees under `.claude/worktrees/` had no `data/` folder and no Yahoo session, so no build agent of #59 to #65 could run the planner live. A suggested fix is `"worktree": {"symlinkDirectories": ["data"]}` in `.claude/settings.local.json`. Auto mode does not let an agent change settings, so the owner must add it. See [Run of issues #59 to #65](run-issues-59-to-65.md).

## Update on 2026-10-26

- At `mccomark21/fantasy-hoops-lab@3fcc4db`, `run_command` in `tests/adds/test_page.py` (lines 416 to 454) runs `main()` end to end in 9 tests. It patches only `page.PAGE`. Thus a feature that writes a new file under `output/` writes the real file during the tests, unless each issue tells the builder to patch that file. A possible fix is one fixture that points `core.common.OUT` at `tmp_path`. See [Review of issue #85](review-issue-85.md).
- On 2026-10-26, PR #86 (`mccomark21/fantasy-hoops-lab@131fdc0`) handled the test-path gap above for `timings.csv` only: `run_command` patches `timing.TIMINGS`. The general fixture for `core.common.OUT` is still open. See [Review of issue #85](review-issue-85.md).
- Idea: after #85 merges, add a CI benchmark test. The test uses a fixed input for a full week and sets a ceiling on the count of search states. #74 and #85 are the two performance issues of the adds planner to date.
- On 2026-10-26, at `mccomark21/fantasy-hoops-lab@9f11902`, the terminal print of the planner failed with `UnicodeEncodeError` when stdout was not UTF-8 (output redirected to a file on Windows). This affects any scheduled or logged run. With `PYTHONIOENCODING=utf-8`, the run ended with exit 0. See [Planning run timings](planning-run-timings.md).

## Weekly wiki lint (2026-10-28)

- On 2026-10-28, the owner approved a weekly wiki lint. It is the cloud routine "Weekly wiki lint (fantasy-hoops-lab)" (https://claude.ai/code/routines/trig_011n2vF4L2HPJ4pvrGcK2cz3). It runs each Monday at 14:00 UTC (9:00 New York time after 2026-11-01), with Claude Sonnet 5.5 and no MCP connectors. The first run is on 2026-11-02.
- The routine changes only `docs/wiki/`. It commits to main as `docs(wiki): lint of YYYY-MM-DD` and makes no commit when nothing needs a change. This follows [Push wiki commits](decision-push-wiki-commits.md).
- The cloud run cannot read the owner's `~/.claude/writing-style.md`, so its prompt states the main Simplified Technical English rules itself.

## Worktrees have no data or auth (2026-10-29)

- On 2026-10-29, the #150 builder found that a worktree has no `data/` and no `.auth/`, because git does not track them. For a live run, it linked the folders of the main checkout into the worktree and removed the links after. No script does this step.

## The share card source is outside git (2026-10-29)

- On 2026-10-29, the README PR #169 changed `card.png`, but its source (`card-a2.html` and `build.py`) lives only in `output/icons/prototype/`, which git ignores. A later change to the card depends on that folder in the main checkout.

## A branch agent in the main checkout (2026-10-29)

- On 2026-10-29, an Impeccable documenter agent made the branch `docs/chart-rules` in the main checkout and left it checked out. The chief of staff then committed a wiki change on that branch by mistake, and its push of `main` sent nothing. The chief of staff moved the commit to `main` as `mccomark21/fantasy-hoops-lab@4e735f7` and rebased the branch to drop it.
- Lesson: an agent that makes a branch works in its own worktree, not in the main checkout. Before a wiki commit, check that the current branch is `main`.

## Gaps seen on 2026-10-30

- Parallel agents shared the session scratchpad. One agent overwrote another agent's `pr.md` after the PR opened. Briefs must give each agent unique scratch file names, for example `<ticket>-pr.md`.
- The venv of the main checkout had no pytest. The #185 builder ran the tests with the system Python 3.11 and `PYTHONPATH=src`.
- No test checked that the font URLs in committed HTML files exist. `docs/design/players-sample.html` loaded a missing font (see [Run of 2026-10-30](run-2026-10-30.md)).
- A reviewer wrote to the owner's `data/` folder on 2026-10-30. The ticket-pipeline reviewer role says a reviewer "changes nothing in the repo", but `data/` is untracked, and the brief did not name it. Briefs must say that `data/` in the main checkout is read-only.
- On 2026-11-01, a sample agent reported that Windows Application Control blocked pandas in its Python, so its generator script could not run. The cause and the scope (one interpreter or all) were not checked. If it hits the project venv, the planning run fails.
- On 2026-11-01, the chief of staff checked the project venv: `import pandas` failed with "DLL load failed while importing strptime: An Application Control policy has blocked this file." The planning run of 2026-10-31 had used the same venv with no error. The planning run cannot run until the owner clears the block. The chief of staff did not try a workaround.

## 2026-11-01: pandas 3.1.0 blocked, 3.0.2 allowed

- On 2026-11-01, the owner said "go for it" to a reinstall of pandas in `.venv` (Python 3.14.3).
- A clean reinstall of pandas 3.1.0 still failed: "DLL load failed while importing strptime: An Application Control policy has blocked this file." So the block is on the 3.1.0 wheel's DLL, not on a damaged file.
- pandas 3.0.2 (the version in the system Python 3.11) imports in `.venv`, and `fantasyhoops.players` and `fantasyhoops.adds` import with it.
- The local, untracked `uv.lock` now pins pandas 3.0.2 (`uv lock --upgrade-package "pandas==3.0.2"`), so `uv sync` does not bring back 3.1.0. `pyproject.toml` still says `pandas>=3.0`. CI on Linux is not affected.
- If a later `uv lock --upgrade` picks 3.1.x again, the block comes back.
- On 2026-11-02, the #218 builder found that the project `.venv` has no pytest or ruff. It ran them from a scratch PYTHONPATH. The dev tools are not installed in the venv by default.

## 2026-11-30: no Python has both pytest and nba_api

- On 2026-11-30, the table-squish agent ran the tests with the system Python 3.11 (it has pytest and Playwright) and `PYTHONPATH=src;.`. That Python has no `nba_api`, so `tests/fetch/test_nba_stats.py` did not run. The base uv Python has no pytest, and Smart App Control blocks the venv. See [Table squish of 2026-11-30](table-squish-2026-11-30.md).

## 2026-12-16: auto mode blocks a subagent from updating or merging a PR

- On 2026-12-16, auto mode blocked a merger subagent three times on PR #306: a rebase with force-push, then `gh pr update-branch 306`, then `gh pr merge 306 --squash`. Earlier on the same day, other merger subagents rebased, force-pushed and squash-merged #297, #298 and #305 with no block. The cause of the difference was not checked.
- A subagent cannot see an owner approval given to the chief of staff, so an approval relayed in a message does not clear the block. On 2026-12-16 the owner approved the update and merge of #306, and the chief of staff ran both commands itself.
- Lesson: when a merger reports a block, the chief of staff asks the owner, then runs the approved command in its own session. See [Run of 2026-12-16](run-2026-12-16.md).

## 2026-12-27: Application Control blocks `_ctypes` in the uv Python 3.14

- On 2026-12-27, the `refresh` run stopped at step 3 (`fantasyhoops.fetch.rotation`) with "DLL load failed while importing _ctypes: An Application Control policy has blocked this file." Steps 1 and 2 ran. Nothing was published.
- The blocked file is in the base interpreter at `AppData\Roaming\uv\python\cpython-3.14-windows-x86_64-none\Lib\ctypes`, not in a pandas wheel. pandas imports `ctypes`, so each pandas step fails. A second `import ctypes` in `.venv` failed the same way.
- So the pandas 3.0.2 pin of 2026-11-01 (above) does not clear this block. This is the fifth Application Control block on this machine since 2026-11-01 (see also [BBM terms](bbm-terms-2026-11-18.md) for 2026-11-24, and [Category balance](category-balance-2026-12-13.md) for a clean run on 2026-12-13).
- The chief of staff did not try a workaround. Fixes put to the owner: allow the file in Windows Security, or rebuild `.venv` on a signed python.org Python 3.14.

## 2026-12-28: `.venv` moved to the signed Python 3.11

- On 2026-12-28, the `refresh` run stopped again on the `_ctypes` block of 2026-12-27 (above). The Windows CodeIntegrity log shows the block at 09:36:41. The uv Python 3.14.3 files are not signed. The python.org Python 3.11.9 files are signed by the Python Software Foundation.
- The chief of staff proposed a rebuild of `.venv` on Python 3.11.9, and the owner asked for help with the work. A subagent ran `uv sync --frozen --extra test --extra lint --python <path of the python.org 3.11>`. The untracked `uv.lock` did not change (pandas 3.0.2).
- The full `refresh` then ran in 1 min 12 s with all 6 steps ok, and published gh-pages `44f3890`. This supersedes the "cannot import pandas" state of 2026-12-27. The test suite did not run on the new venv.
- The old venv stayed on disk as `.venv-py314-backup`.
- Open risk on 2026-12-28: the repo had no `.python-version` file, so a later rebuild could select the uv Python 3.14 again. Smart App Control can also block an unsigned package file, as it did with pandas 3.1.0 on 2026-11-01.

## 2026-12-28: the Monday refresh task never wrote a log

- On 2026-12-28, `monday-refresh.log` did not exist. The System log shows that the PC was off at 07:00 on 2026-12-14, 2026-12-21 and 2026-12-28. The task had `StartWhenAvailable` False, so the likely cause is that Windows refused the late start (0x800710E0). The TaskScheduler Operational log was off, so this is not proven.
- The fix put to the owner: set `StartWhenAvailable` to True. See [Category balance](category-balance-2026-12-13.md) for the task.

- On 2026-12-28, PR #320 added `.python-version` (3.11) as `mccomark21/fantasy-hoops-lab@2bb41b2`. This closes the open risk of the missing `.python-version` file (above). The risk of an unsigned package file stays open.
