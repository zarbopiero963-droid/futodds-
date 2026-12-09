# Collector policy: offline bounded replay

The pure planner lives beside the existing E19 polling and parity audit. It models one quota domain, a caller-provided clock and window, durable reservations, unresolved requests, globally observed throttling, bounded retry, and digest-backed terminal acceptance. An old reservation may leave the time window but remains ineligible for replay until reconciled. The 10,000-event bound is a laboratory guard, not a production journal-compaction design.

This is not a second API client or a replacement for the E06 provider budget ledger. It performs no network, writes, HTTP parsing or scheduling. It does not authenticate the journal, establish cross-process exclusion, choose provider limits, or certify equivalence to Parquet. Do not feed its decisions to a live dispatcher without those independent gates. No API plan is activated.
