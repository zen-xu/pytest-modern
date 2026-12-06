from __future__ import annotations

import io
import sys

import pytest
import rich.console

from pytest_modern import terminal


pytest_plugins = ["pytester"]

PYTEST_MAJOR = int(pytest.__version__.split(".")[0])


@pytest.mark.skipif(PYTEST_MAJOR < 9, reason="built-in subtests need pytest>=9")
def test_passing_subtests_at_verbosity_zero(
    pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch
) -> None:
    """
    Test Scope:
        Reporting of built-in subtests when subtest verbosity is 0.
    Preconditions:
        A project whose ini sets ``-v``, containing a unittest case with two
        passing subtests, a unittest case with one passing and one failing
        subtest, and a ``subtests`` fixture test with two passing subtests.
        Colour output is disabled.
    Events:
        Run pytest with ``-q`` in a subprocess.
    Evaluate:
        The output does not contain ``assert ''``, it shows the real subtest
        failure ``AssertionError: 1 != 0``, it reports ``3 passed, 1 failed``,
        and the exit code is ``TESTS_FAILED``.
    """
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.setenv("TERM", "dumb")
    pytester.makeini("[pytest]\naddopts = -v\n")
    pytester.makepyfile(
        test_sub="""
        import unittest

        class T(unittest.TestCase):
            def test_all_pass(self):
                for i in range(2):
                    with self.subTest(i=i):
                        self.assertEqual(i, i)

            def test_one_fails(self):
                for i in range(2):
                    with self.subTest(i=i):
                        self.assertEqual(i, 0)
        """,
        test_fixture="""
        def test_all_pass(subtests):
            for i in range(2):
                with subtests.test(i=i):
                    assert i == i
        """,
    )
    result = pytester.runpytest_subprocess("-q")
    out = result.stdout.str()
    assert "assert ''" not in out
    assert "AssertionError: 1 != 0" in out
    result.stdout.fnmatch_lines(["*3 passed, 1 failed*"])
    assert result.ret == pytest.ExitCode.TESTS_FAILED


class _Stdout(io.StringIO):
    def __init__(self, tty: bool):
        super().__init__()
        self.tty = tty

    def isatty(self) -> bool:
        return self.tty


def test_reporter_console_legacy_windows(
    monkeypatch: pytest.MonkeyPatch, pytestconfig: pytest.Config
) -> None:
    """
    Test Scope:
        The reporter console disables rich's legacy Windows mode for a pipe and
        leaves it to rich's detection for a terminal.
    Preconditions:
        stdout is a pipe while rich detects a legacy Windows console (as on
        Windows under tox), a tty while it detects one, and a tty while it
        does not.
    Events:
        Create a ModernTerminalReporter in each of these cases.
    Evaluate:
        Its console has legacy_windows disabled for the pipe and, for the tty,
        enabled when rich detects a legacy console and disabled when not.
    """
    for tty, detected in ((False, True), (True, True), (True, False)):
        monkeypatch.setattr(rich.console, "detect_legacy_windows", lambda d=detected: d)
        monkeypatch.setattr(sys, "stdout", _Stdout(tty))
        reporter = terminal.ModernTerminalReporter(pytestconfig)
        assert reporter.console.legacy_windows is (tty and detected)
