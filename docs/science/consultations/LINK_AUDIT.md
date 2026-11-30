# OpenRouter lab link audit

Baseline official catalog: `origin/main` `ea3358c` (PR #21).
This audit is documentation completeness only. It is not a scientific certification.

- Official catalog slots: 511
- Lab draft cards: 511
- Official cards: 511
- UNRESOLVED kept: 44
- Consultation files: 598
- Spend requests linked to consultation JSON: 598
- Unverified lab sources kept (pending / no official DOI): 7249
- Rejected consultant DOIs still present on lab cards, flagged `REJECTED_MISMATCHED_CITATION`: 2
  - slot 6 and slot 7: `10.2307/2532662` (Thompson 1991 Adaptive Cluster Sampling — not Lambert 1992 ZIP)
- Official Crossref-verified DOIs recorded on the relevant lab cards as official-registry sources (not a certification of the consultant drafts):
  - Lambert ZIP (slot 6): `10.2307/1269547`
  - Shin (220 / PB17): `10.2307/2234240`
  - Štrumbelj (220 / PB17): `10.1016/j.ijforecast.2014.02.008`
- The consultant identifier `10.1016/j.ijforecast.2013.12.003` (Sestieri 2014 nowcasting comments) is also flagged as a rejected Štrumbelj mismatch where it appears.
- Unattributed in-flight Sonnet usage remains explicitly marked in `SPEND_RECONCILIATION` (no generation id for the unmatched $0.014354425).

No broken links between the official catalog, lab cards, consultation records, the official registry, and spend reconciliation.
