# ADR-1. Modular monolith with in-process inference

**Status:** Accepted

## Context

NFR-01 (p95 ≤ 2 s), NFR-07 (one-command start), three developers, one 17 MB model.

## Decision

One FastAPI service loads the ONNX model at start-up and calls it through the InferenceEngine interface.

## Alternatives

(a) Separate inference service: independent scaling, but one more deployable, a network hop and duplicated image handling. (b) External AI API: least code, but skin photos leave the system, which conflicts with NFR-02 and NFR-08.

## Trade-off and consequences

A model update needs a restart, and API and model scale together. Accepted, because the model itself takes a median of 5.5 ms per image.

## Revisit when

p95 > 2 s at the tested load, or a second model is added.
