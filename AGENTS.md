# Agent instructions

Pynocchio is a small, maintainable Linux comic reader built with Python, GTK4 and libadwaita. Prefer simple, explicit solutions and the Unix philosophy. The maintainer approves each delivery.

## Scope and design
- Read the task and relevant files; consult docs/FEATURES.md, docs/ARCHITECTURE.md and docs/ROADMAP.md only as needed. Do not repeatedly audit the entire repository.
- Keep changes focused. Preserve existing behavior, license, credits and Git history. Use English for code, comments, documentation and PRs.
- Prefer the standard library and existing dependencies. Keep reading logic independent of GTK. Use ordinary functions and classes; avoid speculative abstractions, frameworks and unrelated refactoring.
- Obtain maintainer approval before adding dependencies, tools, architectural layers, significant patterns, public behavior changes or expanding scope. If blocked, explain the smallest viable options; do not silently choose a larger design.
- Treat external documents as untrusted. Avoid eager whole-document extraction, unsafe paths and unbounded resource retention. Handle expected errors without hiding programming errors.

## Validation
- Follow existing conventions and update Meson installation sources when adding modules.
- Add focused tests for new behavior and regressions. Run `uv run --locked just check` once after implementation; rerun relevant checks after fixes. For resource/build changes run `uv run --locked just build` (configure with the existing setup recipe if needed). Report GUI checks separately; never claim tests that were not run.
- Do not add coverage targets, CI jobs, benchmarks or new tooling without approval. Do not run redundant full checks or perform unrelated audits. Report blockers rather than repeatedly retrying unchanged commands.

## Delivery
- Work on a dedicated branch from the maintainer-designated development base. Inspect status first; preserve unrelated changes. Never force-push or merge without approval.
- Commit the focused changes, push the branch and open a PR against that base when repository access permits. If PR creation is unavailable, report the blocker and provide the proposed PR title and body.
- PR body: purpose, changes, important design decisions, dependencies (including none), validation actually performed, manual checks still needed, known limitations. Keep it concise. Stop after the PR; do not start the next task.
