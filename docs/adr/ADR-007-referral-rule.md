# ADR-7. Referral by the sum of high-risk probabilities

**Status:** Accepted, threshold draft

## Context

NFR-04 needs high-risk sensitivity ≥ 0.80. The top class alone gives 0.760 on the test split.

## Decision

Recommend a prompt visit when P(mel)+P(bcc)+P(akiec) ≥ 0.35. The value was chosen on validation data (≥ 0.85 validation sensitivity).

## Alternatives

(a) Top class only: 0.760 sensitivity, 0.815 specificity. (b) Threshold 0.20: 0.907 / 0.645, with 46 % of photos flagged. (c) Always the same advice: safe, but no information for the user.

## Trade-off and consequences

Test result 0.839 / 0.749; 36.5 % of photos flagged. More unnecessary visits are accepted to miss fewer high-risk lesions.

## Revisit when

The supervisor or a medical expert sets a target, or PB-06 shows different behaviour on photos.
