# Timeouts, Latency, and SLOs

Document ID: DOC-SLO-07

## API client timeout (canonical fact)

For the internal example HttpClient used in training materials, the **default request timeout is 30 seconds**. Retries use exponential backoff with a maximum of **3 attempts**.

## Latency budgets

Interactive chat demos often target p95 latency under a few seconds for retrieval plus generation on free-tier models. Batch eval jobs may tolerate longer runtimes.

## Why timeouts matter in AI QA

Hung HTTP calls freeze eval runners and waste free-tier quota. Tests should assert timeout configuration and handle 429 rate limits gracefully.

## Unrelated finance note (distractor)

Currency conversion rates change daily and must not be used as the HttpClient timeout value.
