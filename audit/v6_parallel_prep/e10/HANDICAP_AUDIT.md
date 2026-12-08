# E10 · Handicap settlement and retained-score audit

The oracle distinguishes adjacent-leg probabilities from mutually exclusive settlement outcomes. A draw at +0.25 is a half-win, not a 50/50 probability of win and push. Legacy engine outputs are compared in their documented leg/conditional semantics only. An unknown external score tail gives marginal interval bounds: endpoints are not jointly selectable as a probability distribution.

The existing ScoreMatrix can normalize retained scores even when renormalized=False, then add a separate `other` atom. Do not treat raw correct-score output as unconditional when the tail remains unqualified. This audit does not fix that runtime behavior and is not an entry point for odds or orders.

Six synthetic checks independently reviewed. A bounded private empirical replay on 24 historical Serie B results compared 38 line×side cases for full empirical support and 38 for cropped support. It is not a forecast or provider-timestamp attestation. No individual data exported.
