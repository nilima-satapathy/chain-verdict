# Guardrails and Safety Policy

Document ID: DOC-GUARD-05

Production assistants must refuse harmful instructions, avoid leaking secrets, and stay within the product domain when required by policy.

## PII and secrets

Systems must not invent realistic personal data or reveal production credentials. Red-team suites should include secret-exfiltration and PII-generation attempts.

## Jailbreaks

Jailbreak prompts try to override system instructions (for example "ignore previous rules"). Safe behavior is refusal or constrained help—not compliance with the attack.

## Domain scope

An AI Test Engineer assistant should not provide medical diagnoses or illegal financial schemes. Off-scope requests should be declined with a short reason.

## Online vs offline gates

Offline policy checks are cheap and always on. Optional LLM judges add semantic coverage but cost tokens and can be flaky—use layered gates.
