# Historical manifest fallback: evidence and limits

The official checkpoint and original state database were read only. The first
three dates appear in the official 13-day prefix but have no direct artifact
rows in that database. Their pinned manifest bytes were downloaded and hashed
before parsing. This adapter does not change certification status.

* 16 September, schema `master-1`: three product roles have historical digest
  and byte counts but no direct IDs. Checking the scoped checksums-sidecar
  parent selected none unambiguously; no first-match or cross-folder fallback.
* 17 September, `MASTER_AUTONOMOUS_V1`: 16 unique independently pinned
  references. Four repeat across the two sections with identical ID, size,
  digest and recorded readback. A direct 253-byte object and one aliased
  9,427,596-byte object were independently reread and hashed in QA.
* 18 September, `MASTER_UNIFIED_V2`: two partitions have historical SHA-256
  and size. One 16,224,800-byte partition was independently reread and
  hashed in QA. The 13 logical product entries carry semantic attestations
  but no historical byte hashes. A current Drive checksum cannot establish
  that those bytes match the historical artifact.

No writes to Drive, no change to 13/437, no production approval inferred.
The standalone reader is groundwork; it is not wired into the production
supervisor. It cannot certify full historical restore based on samples.
