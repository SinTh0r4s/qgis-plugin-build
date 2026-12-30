# qgis-build-backend

[![Python 3.12](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/release/python-3120/)
[![PyCharm](https://img.shields.io/badge/PyCharm-000000?logo=pycharm&logoColor=white)](https://www.jetbrains.com/pycharm/)
[![VS Code](https://img.shields.io/badge/VS%20Code-007ACC?logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyBmaWxsPSJ3aGl0ZSIgcm9sZT0iaW1nIiB2aWV3Qm94PSIwIDAgMjQgMjQiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI%2BPHRpdGxlPlZpc3VhbCBTdHVkaW8gQ29kZTwvdGl0bGU%2BPHBhdGggZD0iTTIzLjE1IDIuNTg3TDE4LjIxLjIxYTEuNDk0IDEuNDk0IDAgMCAwLTEuNzA1LjI5bC05LjQ2IDguNjMtNC4xMi0zLjEyOGEuOTk5Ljk5OSAwIDAgMC0xLjI3Ni4wNTdMLjMyNyA3LjI2MUExIDEgMCAwIDAgLjMyNiA4Ljc0TDMuODk5IDEyIC4zMjYgMTUuMjZhMSAxIDAgMCAwIC4wMDEgMS40NzlMMS42NSAxNy45NGEuOTk5Ljk5OSAwIDAgMCAxLjI3Ni4wNTdsNC4xMi0zLjEyOCA5LjQ2IDguNjNhMS40OTIgMS40OTIgMCAwIDAgMS43MDQuMjlsNC45NDItMi4zNzdBMS41IDEuNSAwIDAgMCAyNCAyMC4wNlYzLjkzOWExLjUgMS41IDAgMCAwLS44NS0xLjM1MnptLTUuMTQ2IDE0Ljg2MUwxMC44MjYgMTJsNy4xNzgtNS40NDh2MTAuODk2eiIvPjwvc3ZnPg%3D%3D)](https://code.visualstudio.com/)
[![pr-checks](https://github.com/SinTh0r4s/qgis-build-backend/actions/workflows/pr-checks.yml/badge.svg)](https://github.com/SinTh0r4s/qgis-build-backend/actions/workflows/pr-checks.yml)
[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![basedpyright - checked](https://img.shields.io/endpoint?url=https://docs.basedpyright.com/latest/badge.json)](https://docs.basedpyright.com)

[![coverage](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/SinTh0r4s/qgis-build-backend/metrics/badge-coverage.json)](https://github.com/SinTh0r4s/qgis-build-backend/blob/metrics/metrics.jsonl)
[![ignored lines](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/SinTh0r4s/qgis-build-backend/metrics/badge-ignored.json)](https://github.com/SinTh0r4s/qgis-build-backend/blob/metrics/metrics.jsonl)

Builds a QGIS plugin zip from your `pyproject.toml` and uploads it to the [QGIS plugin repository](https://plugins.qgis.org). You don't write a `metadata.txt` anymore. It is generated.

This is a plugin for [hatchling](https://hatch.pypa.io), which adds the build target `qgis`. A regular build backend can't do this, because Python build tools only accept wheels and source distributions.

## Quick start

Add the package to your development dependencies with `uv add --group dev qgis-build-backend` and describe your plugin in `pyproject.toml`:

```toml
[project]
name = "my-plugin"
version = "1.0"
description = "Counts trees"
readme = "README.md"
license-files = ["LICENSE"]
authors = [{ name = "Jane Doe", email = "jane@example.com" }]
keywords = ["trees", "raster"]
dependencies = ["scipy"]

[project.urls]
Homepage = "https://example.com"
Repository = "https://github.com/jane/my-plugin"
Issues = "https://github.com/jane/my-plugin/issues"

[tool.qgis-build-backend]
source = "src"
about = "Counts all trees in an aerial picture."
qgis-minimum-version = "4.0"
```

Then run `hatchling build -t qgis`. The zip is written to `dist/`. Install it in QGIS with *Plugins > Manage and Install Plugins > Install from ZIP*.

You always get a zip that you can test locally. If the QGIS plugin repository would reject it, the build prints a warning that lists what is missing.

## Options

These belong in `[tool.qgis-build-backend]`. Only the first three are required.

| Option | Description |
|---|---|
| `source` | Folder with the plugin code. Its content becomes the plugin folder in the zip |
| `about` | Long description of the plugin |
| `qgis-minimum-version` | Oldest supported QGIS version, such as `"4.0"` |
| `qgis-maximum-version` | Newest supported QGIS version. QGIS assumes the last release of the same major version by default |
| `display-name` | Name shown in QGIS. Default: the project name |
| `package-name` | Name of the plugin folder. Default: the project name with underscores. QGIS identifies your plugin by it, so don't change it after the first upload |
| `primary-license` | License file that becomes `LICENSE`. Required if the project has several license files |
| `changelog` | Text file that is copied into the changelog field of `metadata.txt` |
| `icon` | Path of the icon inside the source folder |
| `category` | `Raster`, `Vector`, `Database`, `Mesh` or `Web` |
| `plugin-dependencies` | List of other QGIS plugins that have to be installed |
| `inject-qpip` | Set to `false` to not add [qpip](https://plugins.qgis.org/plugins/a00_qpip/) to the plugin dependencies. Default: `true` |
| `experimental`, `deprecated`, `server`, `has-processing-provider` | Flags for `metadata.txt`. Default: `false` |

To leave files out, use hatchling's own options. Files ignored by git are left out by default.

```toml
[tool.hatch.build.targets.qgis]
exclude = ["Makefile", "*.ts"]
```

## What ends up in the zip

- **Your source folder.** A `metadata.txt`, `requirements.txt`, `README.md` or `LICENSE` in there is ignored with a warning, because these files are generated or belong in the project root.
- **`metadata.txt`**, generated from `pyproject.toml`.
- **`requirements.txt`** with the `dependencies` of the project, if there are any. The plugin qpip installs them in QGIS, so it is added to the plugin dependencies.
- **`LICENSE`**. A single license file is renamed. If there are several, `primary-license` selects one, and the others go into `licenses/`.
- **The readme** of the project.

The same input always gives the same zip. File dates are fixed and can be set with `SOURCE_DATE_EPOCH`.

## Upload

```
qgis-build-backend upload dist/my-plugin-1.0.zip
```

Pass either `--token`, or `--username` and `--password`. The environment variables `QGIS_PLUGIN_TOKEN`, `QGIS_PLUGIN_USERNAME` and `QGIS_PLUGIN_PASSWORD` keep them out of your shell history. A zip that isn't ready for the repository is refused.

> [!NOTE]
> A token belongs to one plugin that already exists. Upload the first version with username and password.

`--repository` selects another server that runs the same software as plugins.qgis.org.

## Development

Download this repository and run `uv sync` inside of it, and you are ready to go! Run `poe pre-commit install` if you want to activate pre-commit-hooks.

> [!TIP]
> `uv sync` installs only the dependencies, not the package itself. Use `uv run --with-editable . qgis-build-backend` to try the command line tool.

### Commands

Run these with `poe <command>`. Additional arguments are passed on to the tool, for example `poe format --check`.

<!-- [[[cog
import tomllib

with open("pyproject.toml", "rb") as file:
    tasks = tomllib.load(file)["tool"]["poe"]["tasks"]

cog.outl("\n| Command | Description |\n|---|---|")
for name, task in tasks.items():
    cog.outl(f"| `{name}` | {task.get('help', '')} |")
cog.outl()
]]] -->

| Command | Description |
|---|---|
| `format` | Formats the entire code base with ruff |
| `lint` | Lints the entire code base with ruff |
| `lint-typani` | Lints the entire code base with typani to guard against issues with it's functional toolkit |
| `fix` | Ruff fixes all safely fixable issues |
| `fix-unsafe` | Ruff fixes issues should work, but have breaking edgecases (risky) |
| `type` | Static type checks via basedpyright |
| `test` | Run unit tests and collect coverage information |
| `coverage` | Show coverage report in terminal |
| `coverage-html` | Renders html coverage report. It will update the existing report such that a reload in the browser will display the new report |
| `coverage-html-show` | Opens the HTML report |
| `verify-coverage` | Run unit tests and require 100% coverage (primarily for CI) |
| `pre-commit` | Forwards additional parameters to pre-commit CLI. Eg. `pre-commit install` activates the configured pre-commit-hooks |
| `update-readme` | Updates the generated sections in README.md |

<!-- [[[end]]] -->
