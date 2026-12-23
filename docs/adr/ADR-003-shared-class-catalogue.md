# ADR-3. One shared class catalogue

**Status:** Accepted (December 2026)

## Context

The ML module, API and app must use the same seven class codes, names, risk levels and texts (FR-04, FR-09, FR-13).

## Decision

Keep them in config/classes.json. The exporter writes the class order into the model metadata, and the API refuses to start when they differ.

## Alternatives

(a) Constants in each module: no shared file, but silent mismatch is possible. (b) Database table only: editable at run time, but training would depend on a database.

## Trade-off and consequences

A text change needs a redeploy. A wrong class order is found at start-up instead of in a wrong result (test_class_mismatch_stops_start_up).

## Revisit when

A medical editor has to change texts without a developer.
