# Contributing to codechu-config

Thanks for thinking about contributing. `codechu-config` is a small,
stdlib-only configuration library — schema validation, dotted-key
access, atomic save, migrations. Patches that stay focused,
well-tested, and dependency-free are warmly received.

## Development setup

```bash
git clone https://github.com/codechu/codechu-config-py.git
cd codechu-config-py
pip install -e ".[dev]"
pytest -q
ruff check src tests
```

## Workflow

- Branch names: `feature/<short>`, `fix/<short>`, `refactor/<short>`,
  `docs/<short>`, `test/<short>`.
- Commit messages: [Conventional Commits](https://www.conventionalcommits.org/)
  (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`).
- Open a PR using the template; describe the *why* in the body.
- One change per PR — keep diffs reviewable.

## Bug reports

A useful bug report includes:

- OS + Python version.
- The schema you defined and the value you tried to set/load.
- The exception (full traceback) or unexpected behaviour.

## Tests

- `pytest -q` must pass; coverage stays at **≥85 %**.
- New feature → new test. Cover the edge cases: missing keys, wrong
  types, out-of-range, choices misses, migration chains, atomic-save
  interruption.

## Public API discipline

The public surface is `Field`, `Schema`, `Config`, `ConfigError`,
`ValidationError`, `MigrationError`. Adding kwargs is fine; renaming or
removing them is a breaking change and ships in a major version bump.

The only optional runtime dependency is `tomli_w` (for writing TOML).
Do not add others without strong justification.

## Style

- `ruff check` + `ruff format` clean.
- Type hints on public APIs (`from __future__ import annotations`).

## Security

If you find a security issue, see [SECURITY.md](SECURITY.md) — do not
open a public issue for it.

## Developer Certificate of Origin (DCO)

Every commit must be signed off with the [DCO](https://developercertificate.org/).
The sign-off certifies that you wrote the patch, or otherwise have the
right to submit it under the project's license. Add a line to your
commit message:

```
Signed-off-by: Your Name <you@example.com>
```

`git commit -s` does this automatically. PRs without sign-off will
be asked to amend before merge.

Contributions are accepted under the project's license (see
[LICENSE](LICENSE)).
