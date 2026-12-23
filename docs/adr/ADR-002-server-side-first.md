# ADR-2. Server-side inference first, on-device later

**Status:** Accepted

## Context

Survey finding F5: 11 of 20 prefer on-device processing, 8 accept a protected server. PA1 scores: hybrid 3.70, on-device 3.50, server 3.40.

## Decision

Build the server path first and keep on-device as a separate late item (PB-18, PB-19).

## Alternatives

On-device only: best privacy and offline use, but every model fix needs an app release and accuracy after conversion is unknown. Hybrid now: highest score, but two inference paths to test before the first is proven.

## Trade-off and consequences

The lowest-scored option is used first. The scores are close, and with an unproven model the ability to replace it without a release matters most. The privacy cost is reduced by consent, EXIF removal, deletion and hosting in Kazakhstan.

## Revisit when

Clinical-photo results (PB-06) are stable enough to fix a model version.
