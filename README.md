

# Modern Pytest

[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
![GitHub License](https://img.shields.io/github/license/zen-xu/pytest-modern)
![PyPI - Python Version](https://img.shields.io/pypi/pyversions/pytest-modern)
![PyPI - Version](https://img.shields.io/pypi/v/pytest-modern)

This plugin incorporates ideas from the implementation of [pytest-rich](https://github.com/nicoddemus/pytest-rich) and takes inspiration from the output style of [nextest](https://nexte.st).

With the plugin installed, it currently outputs this:
<a href="https://asciinema.org/a/728361" target="_blank"><img src="https://asciinema.org/a/728361.svg" /></a>

## Requirements

Python 3.10 or newer and pytest 8 or newer. Python 3.9 is no longer supported
starting with version 0.8.0.

## Output width

On a terminal the output is sized to fit it. When there is no terminal to
measure — CI logs, pipes, `tee` — the width is read from `COLUMNS`, or from
`PYTEST_MODERN_WIDTH` to set it without affecting other tools, falling back to
200 columns when neither is set.

```bash
COLUMNS=140 pytest
```
