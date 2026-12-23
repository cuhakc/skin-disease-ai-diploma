# ADR-8. Host in Kazakhstan for any public demo

**Status:** Proposed

## Context

NFR-08 and Art. 12 of Law 94-V [24]; budget of a student team.

## Decision

Rent a 2 vCPU / 4 GB server from a provider with a data centre in Kazakhstan and run the existing Docker Compose behind a TLS proxy. One published price is 10,350 ₸ per month [25].

## Alternatives

(a) Foreign free tier: no cost, but personal data would be stored abroad. (b) Laptop on a local network: no cost and no exposure, but no availability data for NFR-03 and no phone test over a mobile network.

## Trade-off and consequences

About 31,050 ₸ for three months and the team maintains the server itself.

## Revisit when

If the supervisor does not approve hosting, option (b) is used and NFR-03 is reported as not measured.
