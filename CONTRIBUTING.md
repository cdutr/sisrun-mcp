# Contributing

Issues and PRs are welcome — in English or Portuguese.

## Reporting bugs

Feel free to open an issue for anything that breaks. The most likely failure mode is SisRUN changing their site layout, so please include:

- the output of `python -m sisrun_mcp selftest` (it contains no credentials — but skim it before pasting, it does contain your training data)
- any `warning` field that appeared in a tool result (especially the "detail panels did not render" one — that means the JSF form-state accumulation regressed)
- your Python version and how you installed the package (`uvx`, `pipx`, `pip -e`)

## Suggesting features

Open an issue describing what you'd like to ask your training plan that you currently can't. Keep in mind the project's deliberate constraints:

- **Read-only, forever.** No tool will ever write to SisRUN.
- **Your own account only.** Nothing that touches other athletes' data.
- **Lightweight.** Stdlib + the `mcp` SDK; no HTML-parsing or HTTP dependencies.

## Pull requests

Small and focused beats large and sweeping. Before opening one:

- run `python -m sisrun_mcp selftest` against a real account and confirm the current week still parses with detail panels present
- don't hardcode any `j_idt…` widget id — they change on every SisRUN redeploy; locate elements by stable, human-authored attributes (`title=`, form ids, CSS classes) like the existing code does
- keep requests polite: one week per request, spaced (`REQUEST_DELAY_S`)
