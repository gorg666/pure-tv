# Contributing

Thanks for helping improve Pure TV.

## Getting started

1. Clone the repo and create a virtual environment.
2. Install the engine in editable mode: `pip install -e "./engine[dev]"`.
3. Run tests: `pytest tests` and `python -m compileall engine benchmarks recovery tests`.

## Profiles

- Use factual package names gathered from `adb shell pm list packages` on your own hardware.
- Do not paste proprietary debloat lists from other projects — write original descriptions and groupings.
- Mark new hardware profiles `experimental` until validated on multiple builds.
- Keep `protected_packages` accurate (live TV, GMS, settings, system UI).

## Pull requests

- One logical change per PR when possible.
- Include device model, Android version, and region in the profile notes.
- Document rollback steps if behavior changes.

## Code style

- Python 3.10+, type hints where helpful
- `ruff check engine tests`