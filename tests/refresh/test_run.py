import itertools
import os
import subprocess
import sys

import pytest

from fantasyhoops.refresh import run

MODULES = [
    "fantasyhoops.fetch.bbm",
    "fantasyhoops.fetch.espn",
    "fantasyhoops.fetch.rotation",
    "fantasyhoops.fetch.nba_stats",
    "fantasyhoops.adds.plan",
    "fantasyhoops.trade",
]


class FakeSteps:
    """A fake run_module(): it records the arguments of each step. It returns code for the module fail_at, else 0."""

    def __init__(self, fail_at=None, code=1):
        self.calls, self.fail_at, self.code = [], fail_at, code

    def __call__(self, args):
        self.calls.append(args)
        return self.code if args[0] == self.fail_at else 0


def clock():
    """A fake clock that moves 10 seconds at each call."""
    ticks = itertools.count(0, 10)
    return lambda: next(ticks)


def test_the_run_calls_the_6_steps_in_order():
    steps = FakeSteps()
    assert run.main([], run=steps, clock=clock()) == 0
    assert steps.calls == [[m] for m in MODULES]


def test_no_publish_reaches_steps_5_and_6():
    steps = FakeSteps()
    assert run.main(["--no-publish"], run=steps, clock=clock()) == 0
    assert steps.calls == [*([m] for m in MODULES[:4]), [MODULES[4], "--no-publish"], [MODULES[5], "--no-publish"]]


def test_each_step_prints_one_ok_line_and_the_run_prints_the_total_time(capsys):
    run.main([], run=FakeSteps(), clock=clock())
    lines = capsys.readouterr().out.splitlines()
    assert [line for line in lines if " ... " in line] == [
        "[1/6] BBM projections ... ok (10 s)",
        "[2/6] NBA rosters and schedule ... ok (10 s)",
        "[3/6] Rotation log ... ok (10 s)",
        "[4/6] NBA.com stats ... ok (10 s)",
        "[5/6] Adds plan ... ok (10 s)",
        "[6/6] Trades ... ok (10 s)",
    ]
    assert lines[-1] == "Refresh done. Total time: 2 min 10 s"


def test_a_failed_step_stops_the_run_names_the_step_and_gives_its_command(capsys):
    steps = FakeSteps(fail_at="fantasyhoops.adds.plan", code=2)
    assert run.main(["--no-publish"], run=steps, clock=clock()) == 1
    assert [args[0] for args in steps.calls] == MODULES[:5]  # step 6 does not run
    out = capsys.readouterr().out
    assert "[5/6] Adds plan ... failed (exit code 2)" in out
    assert "To run this step again by itself: python -m fantasyhoops.adds.plan --no-publish" in out
    assert "Refresh done" not in out


def test_the_run_continues_when_the_nba_com_fetch_fails(capsys):
    steps = FakeSteps(fail_at="fantasyhoops.fetch.nba_stats")
    assert run.main(["--no-publish"], run=steps, clock=clock()) == 0
    assert [args[0] for args in steps.calls] == MODULES  # steps 5 and 6 run
    out = capsys.readouterr().out
    assert "[4/6] NBA.com stats ... failed (exit code 1). The run continues with the last good file." in out
    assert "To run this step again by itself: python -m fantasyhoops.fetch.nba_stats" in out
    assert "Refresh done" in out


def test_the_run_continues_when_the_bbm_fetch_fails(capsys):
    steps = FakeSteps(fail_at="fantasyhoops.fetch.bbm")
    assert run.main(["--no-publish"], run=steps, clock=clock()) == 0
    assert [args[0] for args in steps.calls] == MODULES
    out = capsys.readouterr().out
    assert "[1/6] BBM projections ... failed (exit code 1). The run continues with the last good file." in out
    assert "Refresh done" in out


def test_the_refresh_command_exits_non_zero_when_a_step_fails(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["refresh"])
    monkeypatch.setattr(run, "run_module", FakeSteps(fail_at="fantasyhoops.fetch.espn"))
    with pytest.raises(SystemExit) as stop:
        run.cli()
    assert stop.value.code == 1


def test_run_module_runs_python_m_from_the_repo_root(monkeypatch):
    seen = {}

    def fake_run(cmd, cwd):
        seen.update(cmd=cmd, cwd=cwd)
        return subprocess.CompletedProcess(cmd, 3)

    monkeypatch.setattr(subprocess, "run", fake_run)
    assert run.run_module(["fantasyhoops.trade", "--no-publish"]) == 3
    assert seen == {"cmd": [sys.executable, "-m", "fantasyhoops.trade", "--no-publish"], "cwd": run.ROOT}


def test_python_m_fantasyhoops_refresh_shows_the_help():
    """The second name of the command: python -m fantasyhoops.refresh. --help runs no step."""
    env = {**os.environ, "PYTHONPATH": str(run.ROOT / "src")}
    result = subprocess.run(
        [sys.executable, "-m", "fantasyhoops.refresh", "--help"], capture_output=True, text=True, cwd=run.ROOT, env=env
    )
    assert result.returncode == 0, result.stderr
    assert "--no-publish" in result.stdout
