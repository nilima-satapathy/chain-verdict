# Test Strategy Basics

Document ID: DOC-STRATEGY-01

A test strategy defines the overall approach to quality for a product release. It answers what to test, how deep to go, and which risks matter most.

## Risk-based testing

Risk-based testing prioritizes scenarios by impact and likelihood of failure. Critical payment and authentication flows usually rank higher than cosmetic UI polish.

## Regression strategy

A regression suite protects previously working behavior after code changes. Effective regression suites are stable, automated where ROI is clear, and reviewed when product risk shifts.

## Exit criteria

Release exit criteria might include: no open Sev-1 defects, agreed automation pass rate, and sign-off from QA and engineering leads.

## What this document is not

This document does not describe embedding models, vector databases, or RAG retrieval algorithms. Those topics live in separate GenAI quality docs.
