# ADR-5. Hard delete on user request

**Status:** Accepted (December 2026)

## Context

FR-11, NFR-02, data minimisation.

## Decision

Delete rows and image files immediately; foreign keys cascade from the user.

## Alternatives

(a) Soft delete with a retention period: recovery is possible, but photos stay after the user asked for removal. (b) Anonymise: keeps statistics, but a skin photo may still identify a person.

## Trade-off and consequences

A mistaken deletion cannot be undone, so the app asks for confirmation. Copies in backups are removed when the backup expires; the period is set in PB-07.

## Revisit when

A legal retention duty is found in PB-03.
