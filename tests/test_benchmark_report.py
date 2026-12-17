from __future__ import annotations

import pytest


pytest_plugins = ["pytester"]
pytest.importorskip("pytest_benchmark")


def test_benchmark_names_verbatim(
    pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch
) -> None:
    """
    Test Scope:
        Benchmark table title and benchmark summary rows when the group name
        and benchmark names contain Rich markup.
    Preconditions:
        A benchmark in the group ``g [/a] [bold]b[/bold]``, parametrized with
        the ids ``red`` and ``blue``. Colour output is disabled.
    Events:
        Run pytest in a subprocess with one benchmark round.
    Evaluate:
        The exit code is ``OK``, stdout contains the title
        ``benchmark: g [/a] [bold]b[/bold]``, and the lines after
        ``Benchmark Summary`` contain the group name, ``test_b[red]`` and
        ``test_b[blue]`` unchanged.
    """
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.setenv("TERM", "dumb")
    group = "g [/a] [bold]b[/bold]"
    pytester.makepyfile(
        f"""
        import pytest

        @pytest.mark.benchmark(group="{group}")
        @pytest.mark.parametrize("x", [1, 2], ids=["red", "blue"])
        def test_b(benchmark, x):
            benchmark(lambda: None)
        """
    )
    result = pytester.runpytest_subprocess(
        "--benchmark-min-rounds=1", "--benchmark-max-time=0"
    )
    assert result.ret == pytest.ExitCode.OK
    out = result.stdout.str()
    assert f"benchmark: {group}" in out
    summary = out.partition("Benchmark Summary")[2]
    for name in (group, "test_b[red]", "test_b[blue]"):
        assert name in summary
