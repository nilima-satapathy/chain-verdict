# GenAI Evaluation Guide

Document ID: DOC-GENAI-EVAL-03

Evaluating large language model applications requires more than a single accuracy number. Quality is multi-dimensional and often non-deterministic.

## Golden datasets

A golden dataset is a curated set of prompts with reference answers or grading rubrics. It is the ground truth for regression when prompts or models change.

## Core RAG metrics

- **Answer relevancy**: Does the answer address the user question?
- **Faithfulness**: Is the answer grounded in retrieved context (not hallucinated)?
- **Contextual relevancy / precision**: Were the retrieved chunks useful for the question?

## LLM-as-judge

An LLM-as-judge uses a stronger or separate model to score outputs against a rubric. Judges can be noisy; pair them with deterministic checks for CI stability.

## DeepEval and similar tools

Libraries such as DeepEval integrate metrics into Pytest-style gates. Use opt-in flags for expensive judge calls in continuous integration.
