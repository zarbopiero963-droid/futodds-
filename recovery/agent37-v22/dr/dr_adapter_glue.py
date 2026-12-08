"""Private DR controller adapter. Ports own durability, access and deadlines."""
import snapshot_delta as delta
import dr_backup_sidecar as sidecar

class FullSnapshotGap(Exception):
    pass

class Adapter:
    def __init__(self, *, export_observed, read_tip, stage, load_staged,
                 upload_reserved, read_object, commit_tip):
        self.export_observed = export_observed
        self.read_tip = read_tip
        self.stage = stage
        self.load_staged = load_staged
        self.upload_reserved = upload_reserved
        self.read_object = read_object
        self.commit_tip = commit_tip

    def _anchor(self, cursor):
        # Resolve by exact cursor, never by whichever generation is listed last.
        # Port independently verifies its externally retained receipt/chain pin.
        receipt_pin, snapshot_pin, raw = self.read_tip(cursor)
        i, _ = delta.decode_snapshot(raw, snapshot_pin)
        delta.require(i["cursor_sha256"] == cursor and sidecar._sha(receipt_pin))
        return receipt_pin, snapshot_pin, raw, i

    def exporter(self, target, previous_cursor):
        _, old_pin, previous, old_idx = self._anchor(previous_cursor)
        delta.require(old_idx["next_inventory_index"] + 1 == target)
        observed = self.export_observed()  # read-only production state; fresh private destination
        if observed is None:
            return None
        current_pin, current = observed
        i,new = delta.decode_snapshot(current,current_pin)
        gen, cursor = i["next_inventory_index"],i["cursor_sha256"]
        if gen < target:
            # One generation lower is benign iff it is the very same snapshot.
            delta.require(gen == target-1 and cursor == previous_cursor and current_pin == old_pin)
            return None
        if gen > target:
            _, old = delta.decode_snapshot(previous,old_pin)
            delta.require(all(new.get(k)==v for k,v in old.items()
                              if k not in (delta.CURSOR,delta.INDEX))
                          and all(i["journal_verified_sha256"].get(k)==v
                                  for k,v in old_idx["journal_verified_sha256"].items()))
            # Unconfirmed full artifacts are not publishable through the delta path.
            raise FullSnapshotGap
        artifact=delta.encode(previous,current,previous_pin=old_pin,current_pin=current_pin)
        desc={"generation":gen,"cursor_sha256":cursor,"previous_cursor_sha256":previous_cursor,
              "artifact_sha256":delta.sha(artifact),"size":len(artifact)}
        self.stage(desc["artifact_sha256"],artifact)  # create-only digest store, fsync before return
        return desc

    def _bytes(self, value, desc):
        delta.require(type(value) is bytes and len(value)==desc["size"]
                      and delta.sha(value)==desc["artifact_sha256"])
        return value

    def publisher(self, intent, desc):
        blob=self._bytes(self.load_staged(desc["artifact_sha256"]),desc)
        return self.upload_reserved(intent,desc,blob)

    def readback(self, object_id, desc):
        remote=self.read_object(object_id,desc)
        if remote is None:
            return None
        blob=self._bytes(remote,desc)
        pin, previous_pin, previous, _ = self._anchor(desc["previous_cursor_sha256"])
        raw=delta.apply(previous,blob,previous_pin=previous_pin,delta_pin=desc["artifact_sha256"])
        current_pin=delta.sha(raw)
        i,_=delta.decode_snapshot(raw,current_pin)
        delta.require(i["cursor_sha256"]==desc["cursor_sha256"]
                      and i["next_inventory_index"]==desc["generation"])
        receipt={"schema":"FUTODDS_DR_TIP_RECEIPT_V1","kind":"IMMUTABLE_DELTA",
                 "parent_receipt_sha256":pin,"parent_snapshot_sha256":previous_pin,
                 "reconstructed_snapshot_sha256":current_pin,"descriptor":dict(desc),
                 "object_id":object_id}
        expected=delta.sha(delta.canonical(receipt))
        # CAS or equivalent compare-parent/fork detection AND independent exact receipt readback.
        # Already committed identical receipt accepts replay after local controller crash.
        proven=self.commit_tip(pin,expected,receipt)
        if proven is None:
            return None
        delta.require(proven==expected)
        return {"object_id":object_id,"artifact_sha256":desc["artifact_sha256"],"size":desc["size"]}

    def tick(self,journal):
        try:
            return sidecar.advance(journal,self.exporter,self.publisher,self.readback)
        except FullSnapshotGap:
            return "BACKUP_GAP_EXPLICIT_FULL_SNAPSHOT_REQUIRED"
