# Agent instructions

Gibi is a small, maintainable Linux comic reader built with Python, GTK4 and libadwaita. Prefer simple, explicit solutions and the Unix philosophy. The maintainer approves each delivery.

Follow the shared [development conventions](CONTRIBUTING.md#development-conventions),
including the guidance on language, vertical spacing and tests. Apply the
[NEWS guidance](CONTRIBUTING.md#maintaining-news) and
[submission conventions](CONTRIBUTING.md#submitting-changes) to new changes.

## Scope, Design and Architectural Awareness
- Read the task and relevant files; consult docs/FEATURES.md, docs/ARCHITECTURE.md and docs/ROADMAP.md only as needed. Do not repeatedly audit the entire repository.
- Keep changes focused. Preserve existing behavior, license, credits and Git history.
- Prefer the standard library and existing dependencies. Keep reading logic independent of GTK. Use ordinary functions and classes; avoid speculative abstractions, frameworks and unrelated refactoring.
- Obtain maintainer approval before adding dependencies, tools, architectural layers, significant patterns, public behavior changes or expanding scope. If blocked, explain the smallest viable options; do not silently choose a larger design.
- Treat external documents as untrusted. Avoid eager whole-document extraction, unsafe paths and unbounded resource retention. Handle expected errors without hiding programming errors.
- Investigate beyond the immediate task when necessary
  to understand architectural implications.
- Keep implementation within the approved scope.
- Before adding new code, evaluate whether existing
  code can be reused, simplified, or refactored.
- Do not introduce workarounds merely to avoid
  discussing an inadequate interface.
- Surface architectural problems discovered during
  implementation.

## Validation
- Follow existing conventions and update Meson installation sources when adding modules.
- Add focused tests for new behavior and regressions. Run `uv run --locked just check` once after implementation; rerun relevant checks after fixes. For resource/build changes run `uv run --locked just build` (configure with the existing setup recipe if needed). Report GUI checks separately; never claim tests that were not run.
- Do not add coverage targets, CI jobs, benchmarks or new tooling without approval. Do not run redundant full checks or perform unrelated audits. Report blockers rather than repeatedly retrying unchanged commands.

## Delivery
- Work on a dedicated branch from the maintainer-designated development base. Inspect status first; preserve unrelated changes. Never force-push or merge without approval.
- Commit the focused changes, push the branch and open a PR against that base when repository access permits. If PR creation is unavailable, report the blocker and provide the proposed PR title and body.
- Follow the shared PR guidance. Keep the summary concise, state explicitly when there are no new dependencies and report validation limitations. Stop after the PR and do not start the next task.

## Proportionate robustness

- Gibi is a comic reader, not a general-purpose archive manager.
- Prioritize common, well-formed comic archives and real-world usage.
- Delegate archive parsing, decompression and integrity checking to the selected libraries.
- Prefer handling expected operation failures over adding preventive validation for uncommon archive structures.
- Avoid duplicating library validation or compensating for every backend limitation.
- Do not introduce complexity solely to address hypothetical edge cases.
- Preserve basic resource management, safe file handling and reader state on expected failures.
- Keep tests focused on core functionality and meaningful regressions.
- Evaluate automated review suggestions against the project's scope and maintenance goals. Do not implement every suggestion automatically.
- Address uncommon compatibility issues when they are encountered in real usage.
