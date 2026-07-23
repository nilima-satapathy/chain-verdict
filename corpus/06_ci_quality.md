# CI Quality for AI Systems

Document ID: DOC-CI-06

Continuous integration for GenAI should keep a **fast deterministic smoke** path and an **optional expensive eval** path.

## Smoke path

Unit tests for parsers, taxonomy, schema validation, and fixture SUT responses should pass without API keys.

## Eval path

Nightly or manual workflows can run DeepEval (or similar) metrics against a seed golden set when secrets are present.

## Quotas and free tiers

Track token usage when using free cloud models. Prefer smaller seed case sets for pull requests; run full suites on a schedule.

## Flaky judges

If an LLM judge is non-deterministic, allow limited retries or require human review for borderline scores instead of blocking every flake.
