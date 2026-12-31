# qgis-plugin-build

[![PyPI](https://img.shields.io/pypi/v/qgis-plugin-build)](https://pypi.org/project/qgis-plugin-build/)

[![Python 3.12](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/release/python-3120/)
[![PyCharm](https://img.shields.io/badge/PyCharm-000000?logo=pycharm&logoColor=white)](https://www.jetbrains.com/pycharm/)
[![VS Code](https://img.shields.io/badge/VS%20Code-007ACC?logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyBmaWxsPSJ3aGl0ZSIgcm9sZT0iaW1nIiB2aWV3Qm94PSIwIDAgMjQgMjQiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI%2BPHRpdGxlPlZpc3VhbCBTdHVkaW8gQ29kZTwvdGl0bGU%2BPHBhdGggZD0iTTIzLjE1IDIuNTg3TDE4LjIxLjIxYTEuNDk0IDEuNDk0IDAgMCAwLTEuNzA1LjI5bC05LjQ2IDguNjMtNC4xMi0zLjEyOGEuOTk5Ljk5OSAwIDAgMC0xLjI3Ni4wNTdMLjMyNyA3LjI2MUExIDEgMCAwIDAgLjMyNiA4Ljc0TDMuODk5IDEyIC4zMjYgMTUuMjZhMSAxIDAgMCAwIC4wMDEgMS40NzlMMS42NSAxNy45NGEuOTk5Ljk5OSAwIDAgMCAxLjI3Ni4wNTdsNC4xMi0zLjEyOCA5LjQ2IDguNjNhMS40OTIgMS40OTIgMCAwIDAgMS43MDQuMjlsNC45NDItMi4zNzdBMS41IDEuNSAwIDAgMCAyNCAyMC4wNlYzLjkzOWExLjUgMS41IDAgMCAwLS44NS0xLjM1MnptLTUuMTQ2IDE0Ljg2MUwxMC44MjYgMTJsNy4xNzgtNS40NDh2MTAuODk2eiIvPjwvc3ZnPg%3D%3D)](https://code.visualstudio.com/)
[![pr-checks](https://github.com/SinTh0r4s/qgis-plugin-build/actions/workflows/pr-checks.yml/badge.svg)](https://github.com/SinTh0r4s/qgis-plugin-build/actions/workflows/pr-checks.yml)
[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![basedpyright - checked](https://img.shields.io/endpoint?url=https://docs.basedpyright.com/latest/badge.json)](https://docs.basedpyright.com)
[![changelog](https://img.shields.io/badge/changelog-towncrier-blue)](https://github.com/SinTh0r4s/qgis-plugin-build/blob/main/CHANGELOG.md)

[![coverage](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/SinTh0r4s/qgis-plugin-build/metrics/badge-coverage.json)](https://github.com/SinTh0r4s/qgis-plugin-build/blob/metrics/metrics.jsonl)
[![ignored lines](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/SinTh0r4s/qgis-plugin-build/metrics/badge-ignored.json)](https://github.com/SinTh0r4s/qgis-plugin-build/blob/metrics/metrics.jsonl)

Builds a QGIS plugin zip from your `pyproject.toml` and uploads it to the [QGIS plugin repository](https://plugins.qgis.org). You don't write a `metadata.txt` anymore. It is generated.

This is a plugin for [hatchling](https://hatch.pypa.io), which adds the build target `qgis-plugin-build`. A regular build backend can't do this, because Python build tools only accept wheels and source distributions.

## Quick start

Add the package to your development dependencies with `uv add --group dev qgis-plugin-build` and describe your plugin in `pyproject.toml`:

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

[tool.qgis-plugin-build]
source = "src"
about = "Counts all trees in an aerial picture."
qgis-minimum-version = "4.0"
```

Then run `hatchling build -t qgis-plugin-build`. The zip is written to `dist/`. Install it in QGIS with *Plugins > Manage and Install Plugins > Install from ZIP*.

You always get a zip that you can test locally. If the QGIS plugin repository would reject it, the build prints a warning that lists what is missing.

## Options

These belong in `[tool.qgis-plugin-build]`.

<!-- [[[cog
import json

from qgis_plugin_build._build._options import Options

cog.outl("\n| Option | Default | Description |\n|---|---|---|")
for field in Options.model_fields.values():
    default = "**required**" if field.is_required() else "" if field.default is None else f"`{json.dumps(field.default)}`"
    cog.outl(f"| `{field.alias}` | {default} | {field.description} |")
cog.outl()
]]] -->

| Option | Default | Description |
|---|---|---|
| `source` | **required** | Folder with the plugin code. Its content becomes the plugin folder in the zip. |
| `about` | **required** | Long description of the plugin. The short one is description in [project]. |
| `qgis-minimum-version` | **required** | Oldest supported QGIS version, such as "4.0". |
| `qgis-maximum-version` |  | Newest supported QGIS version, such as "4.99". If not set, QGIS assumes all versions with the same major version. |
| `display-name` |  | Plugin name shown in QGIS. If not set, the project name is used. |
| `package-name` |  | Name of the plugin folder. If not set, the project name with underscores is used. QGIS identifies the plugin by it, so don't change it after the first upload. |
| `primary-license` |  | License file that is added to the zip as LICENSE, the only name the QGIS plugin repository accepts. Only needed if the project has several license files. The others are added to the folder licenses. |
| `changelog` |  | Text file, such as "CHANGELOG.md". Its content is shown as changelog in QGIS. |
| `icon` |  | Path of the plugin icon, starting at the project root, such as "icon.png". An icon outside the source folder is added to the top level of the plugin folder. |
| `category` |  | QGIS menu the plugin belongs to: Raster, Vector, Database, Mesh or Web. |
| `plugin-dependencies` | `[]` | Other QGIS plugins that QGIS installs together with this one. |
| `inject-qpip` | `true` | Adds the QGIS plugin qpip to plugin-dependencies if the project has Python dependencies. qpip installs them in QGIS. Set it to false if you provide them in another way. |
| `experimental` | `false` | Marks this version as experimental. QGIS hides it unless the user allows experimental plugins. |
| `deprecated` | `false` | Marks the whole plugin as deprecated, not only this version. |
| `server` | `false` | The plugin has an interface for QGIS Server. |
| `has-processing-provider` | `false` | The plugin adds algorithms to the QGIS processing toolbox. |

<!-- [[[end]]] -->

To leave files out, use hatchling's own options. Files ignored by git are left out by default.

```toml
[tool.hatch.build.targets.qgis-plugin-build]
exclude = ["Makefile", "*.ts"]
```

## What ends up in the zip

- **Your source folder.** A `metadata.txt`, `requirements.txt`, `README.md` or `LICENSE` in there is ignored with a warning, because these files are generated or belong in the project root.
- **`metadata.txt`**, generated from `pyproject.toml`.
- **`requirements.txt`** with the `dependencies` of the project, if there are any. The plugin qpip installs them in QGIS, so it is added to the plugin dependencies.
- **`LICENSE`**. A single license file is renamed. If there are several, `primary-license` selects one, and the others go into `licenses/`.
- **The readme** of the project.
- **The icon**, if it is outside of the source folder. A file with the same name at the top level of the source folder is ignored with a warning.

The same input always gives the same zip. File dates are fixed and can be set with `SOURCE_DATE_EPOCH`.

## Upload

```
qgis-plugin-publish dist/my-plugin-1.0.zip
```

Pass either `--token`, or `--username` and `--password`. The environment variables `QGIS_PLUGIN_TOKEN`, `QGIS_PLUGIN_USERNAME` and `QGIS_PLUGIN_PASSWORD` keep them out of your shell history. The repository checks the zip and refuses it if something is missing. The build warns you about the same problems.

> [!NOTE]
> A token belongs to one plugin that already exists. Upload the first version with username and password.

`--repository` selects another server that runs the same software as plugins.qgis.org.

## Development

Download this repository and run `uv sync` inside of it, and you are ready to go! Run `poe pre-commit install` if you want to activate pre-commit-hooks.

### Release on PyPi

Go to [Workflow: Release](https://github.com/SinTh0r4s/qgis-plugin-build/actions/workflows/pypi-release.yml) and manually start the release workflow with and supply the target version. It will automatically update the changelog, tag the release and publish it on PyPi.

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
| `format` | Format all files with ruff |
| `lint` | Lint all files with ruff |
| `lint-typani` | Check that typani is used correctly |
| `fix` | Fix lint issues with ruff, safe fixes only |
| `fix-unsafe` | Fix lint issues with ruff, including fixes that may change behavior. Review the result |
| `type` | Check types with basedpyright |
| `test` | Run the unit tests and write the HTML coverage report |
| `coverage-show` | Open the HTML coverage report from the last `poe test`. Refreshing the page updates to the new latest report |
| `pre-commit` | Run pre-commit, for example `poe pre-commit install` to activate the hooks |
| `changelog` | Add a changelog entry, for example `poe changelog fix Icon was missing` |
| `update-readme` | Update the generated sections in README.md |

<!-- [[[end]]] -->
