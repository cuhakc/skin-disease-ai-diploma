# ADR-6. Uniform error body {code, message}

**Status:** Accepted (December 2026)

## Context

Errors must be shown in RU, KK and EN (FR-08).

## Decision

Every error returns a stable machine code; the app maps it to a translated text.

## Alternatives

(a) Framework defaults: no work, but different shapes and English text. (b) Server-side translation of errors: thinner client, but texts are split between two places.

## Trade-off and consequences

A new code needs a change in the app strings; the key-parity test covers missing translations.

## Revisit when

A second client is added.
