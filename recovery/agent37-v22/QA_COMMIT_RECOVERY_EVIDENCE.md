# Recovery across an uncertain commit in the QA clone

This path only accepts the isolated transaction type and cannot use the
official MASTER checkpoint. The SQLite intent records exact source and
manifest identity at full synchronization before submitting a conditional
append; it retains the clone scope and refuses rebinding. Restart runs a read
rather than a second write. An absent uncertain append holds subsequent work,
since absence alone is not evidence that the first request cannot arrive.

* Offline: five targeted regression cases, including actual abrupt process
  exit before first submission, response lost after accepted write with a
  fixture, rollback detection, and changed source/manifest refusal.
* Native Drive QA: created one new private clone bound to the exact historical
  baseline and used the authentic first-pilot receipt. A child process
  successfully appended one record through conditional Drive v2 write and
  immediately exited before recording local success. The parent reopened the
  intent and confirmed the exact append. Re-observation preserved remote ETag
  and bytes and still had one entry.
* Not implied: ability to write the official checkpoint, rollback of the
  official ledger, host reboot qualification, publication or production start.
  A non-observed uncertain append remains blocked; fencing and a separately
  verified resolution are still required before a new attempt.
