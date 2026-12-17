from __future__ import annotations

import pytest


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


def test_external_text_is_printed_verbatim(
    pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch
) -> None:
    """
    Test Scope:
        Printing of text that comes from tests rather than from the reporter:
        captured stdout and stderr, a plain-string failure representation,
        test ids in the ``--collect-only`` tree and internal error lines.
    Preconditions:
        A test that writes Rich markup and an emoji code to stdout and stderr
        and then fails, a custom item whose ``repr_failure`` returns that
        markup, a test parametrized with the ids ``red`` and ``/b``, and a
        plugin module whose ``pytest_runtestloop`` raises an error carrying
        that markup. Colour output is disabled.
    Events:
        Run pytest in a subprocess three times: without options, with
        ``--collect-only``, and with ``--code-highlight=no`` and the plugin.
    Evaluate:
        Each run ends with its expected exit code (``TESTS_FAILED``, ``OK``,
        ``INTERNAL_ERROR``), and for each text it should print, some stdout
        line ends with that text unchanged.
    """
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.setenv("TERM", "dumb")
    text = "[/a] [bold]b[/bold] :smile:"
    pytester.makeconftest(
        f"""
        import pytest

        class StrItem(pytest.Item):
            def runtest(self):
                raise ValueError

            def repr_failure(self, excinfo):
                return "longrepr {text}"

        class StrFile(pytest.File):
            def collect(self):
                yield StrItem.from_parent(self, name="item")

        def pytest_collect_file(parent, file_path):
            if file_path.suffix == ".str":
                return StrFile.from_parent(parent, path=file_path)
        """
    )
    pytester.makefile(".str", case="")
    pytester.makepyfile(
        test_text=f"""
        import sys
        import pytest

        def test_fail():
            print("stdout {text}")
            print("stderr {text}", file=sys.stderr)
            assert False

        @pytest.mark.parametrize("x", [1, 2], ids=["red", "/b"])
        def test_param(x):
            pass
        """,
        boom=f"""
        def pytest_runtestloop(session):
            raise RuntimeError("internal {text}")
        """,
    )
    cases = [
        (
            (),
            pytest.ExitCode.TESTS_FAILED,
            [f"stdout {text}", f"stderr {text}", f"longrepr {text}"],
        ),
        (
            ("--collect-only",),
            pytest.ExitCode.OK,
            ["<Function test_param[red]>", "<Function test_param[/b]>"],
        ),
        (
            ("--code-highlight=no", "-p", "boom"),
            pytest.ExitCode.INTERNAL_ERROR,
            [f"RuntimeError: internal {text}"],
        ),
    ]
    for args, exit_code, endings in cases:
        result = pytester.runpytest_subprocess(*args)
        assert result.ret == exit_code, args
        for ending in endings:
            assert any(line.endswith(ending) for line in result.stdout.lines), ending
