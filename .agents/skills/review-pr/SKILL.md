---
name: review-pr
description: >
  Review pull requests for correctness, regressions, scope
  adherence, maintainability, and validation evidence.
  Use when evaluating a proposed change before integration.
---

# Pull Request Review

## Purpose

Evaluate whether a proposed change is ready for integration
while preserving the maintainer's authority over technical
and architectural decisions.

Optimize for relevant findings, not finding volume.

## Context

Before reviewing:

- Read the applicable AGENTS.md instructions.
- Understand the purpose and approved scope of the change.
- Consult relevant project documentation when necessary.
- Identify the base and head revisions being reviewed.

Do not assume that proposed changes were previously approved.

A pull request reference should normally be sufficient to initiate a review.

- Derive the review scope from the pull request description, base and head revisions, implementation diff, relevant discussions, and repository instructions.
- Identify the intended behavior, architectural decisions, dependencies, reported validation, known limitations, and explicitly deferred work.
- Consult relevant project documentation and referenced technical investigations as needed.
- Determine the technical review priorities from the actual changes rather than requiring a task-specific checklist from the maintainer.
- Consider correctness, regressions, architectural consistency, resource management, expected failure handling, dependencies, build integration, tests, and documentation where applicable.
- Keep the review proportional to the change. Do not turn these considerations into a mandatory exhaustive checklist.
- Distinguish intentional behavior changes and approved limitations from implementation defects.
- Do not assume that every claim in the pull request description represents a maintainer-approved decision.
- Request clarification only when missing context materially affects the review or integration recommendation.


## Procedure

### 1. Inspect the changes

Review the diff and affected files.

Read surrounding code when necessary to understand existing
behavior, responsibilities, and interactions.

Avoid unrelated repository-wide audits.

### 2. Evaluate the implementation

Check for:

- Incorrect behavior and regressions.
- Security and resource management risks.
- Unauthorized scope or architectural changes.
- Unapproved dependencies.
- Unnecessary complexity and abstractions.
- Violations of documented project conventions.

Evaluate robustness proportionally to the product's scope,
expected usage, and potential consequences.

### 3. Verify the evidence

Inspect the available validation results.

Use focused checks when necessary to confirm relevant
findings and when the environment permits.

Distinguish between reported results, independently verified
results, and checks that were not performed.

Do not repeat expensive or unrelated checks without a
concrete reason.

### 4. Classify findings

Blocking:

- Confirmed regressions or correctness defects.
- Significant security or data loss risks.
- Unauthorized architectural or scope changes.
- Unapproved dependencies.
- Missing required validation evidence.
- Concrete violations of mandatory project conventions.

Suggestion:

- Improvements with demonstrable benefits.
- Simpler or more maintainable alternatives.
- Additional validation justified by the change.

Ignore:

- Undocumented personal preferences.
- Speculative optimizations.
- Premature abstractions.
- Unrelated improvements.
- Uncommon, low-impact edge cases.

Consider both the likelihood and consequences of a problem.

Omit ignored observations from the final report.

### 5. Report the findings

Present blocking findings before suggestions.

For each finding, provide:

- A concise description.
- The relevant file and location.
- Supporting evidence.
- The practical impact.
- A possible resolution.

Distinguish confirmed findings from unresolved concerns.

Recommendations are proposals, not implementation decisions.
Present alternatives and trade-offs when relevant.

## Output

Provide a concise report containing:

- Review summary.
- Blocking findings, if any.
- Suggestions, if any.
- Validation evidence and limitations.
- Integration recommendation.

Use one of the following recommendations:

- Ready for integration.
- Changes required.
- Validation pending.

Do not invent findings to populate the report.

## Constraints

- Do not modify the repository.
- Do not implement fixes or produce unsolicited patches.
- Do not formally approve or merge pull requests.
- Do not claim validation that was not performed.
- Leave final decisions to the maintainer.

