# Contributing

## Ground rules
- Keep changes small, reproducible, and documented.
- Never commit secrets or private reference videos.
- Add tests for new parsing, validation, and rendering behavior.
- Preserve the evidence boundary: do not invent observations about reference media.
- Do not add paid APIs or metered cloud services as default dependencies.
- Keep Windows 11 setup instructions current.

## Development
```powershell
python -m pip install -e ".[dev]"
pytest -q
python -m compileall -q src
```

## Pull requests
Describe the user problem, implementation, tests actually run, known limitations, and any cost/network requirements. Include a short rendered sample only if it contains original or licensed assets.
