# ADR-4. Stateless JWT, 60 minutes, no refresh token

**Status:** Accepted (December 2026)

## Context

One API service, mobile client, NFR-06.

## Decision

HS256 token with 60-minute expiry, stored in the secure storage of the phone.

## Alternatives

(a) Server sessions: can be revoked at once, but need shared state. (b) Refresh tokens: fewer sign-ins, but rotation and revocation must be built.

## Trade-off and consequences

The user signs in again after an hour, and a stolen token works until it expires.

## Revisit when

The usability test (PB-08) shows that repeated sign-in is a problem.
