# API Testing Handbook

Document ID: DOC-API-02

API tests validate contracts between services without a full UI. They are faster feedback loops than end-to-end browser tests for many backend changes.

## Contract testing

JSON Schema (or similar) checks ensure response shapes stay compatible. Status codes, required fields, and error payloads should be asserted deliberately.

## Negative testing

Negative API tests cover invalid auth, missing fields, unknown routes, and oversized payloads. Happy-path-only suites miss production failures.

## Recommended stack notes

For portfolio and team practice, Python Pytest with a reusable HTTP client, fixtures, and parametrized cases is a common maintainable pattern.

## Distractor paragraph (unrelated to API timeouts)

The office cafeteria menu rotates weekly and is not part of service-level objectives. Do not use cafeteria information to answer timeout questions.
