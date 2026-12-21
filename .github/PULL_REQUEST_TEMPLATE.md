## What changed

<!-- Short summary. Include the Windows impact if any. -->

## Issue

Closes #

## Alpha gate

- [ ] `uv run pytest tests/` passes locally
- [ ] `uv run ruff check .` passes
- [ ] `uv run mypy src/` passes
- [ ] Auth-gate tests updated if endpoints or auth dependencies changed
- [ ] Windows-only behaviour called out (needs manual validation on the Windows box)

## Windows pull (after merge)

```powershell
git fetch --all
git pull --ff-only origin main
uv sync --frozen
```

Then restart the API and report findings with the `alpha-bug` issue template.
