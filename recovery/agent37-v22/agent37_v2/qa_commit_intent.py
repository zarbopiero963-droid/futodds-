"""QA-only append intent: observe first, retry only after an explicit fresh fence."""
import json
import os
from pathlib import Path
import sqlite3

from .master_clone_tx import MasterCloneTransaction, _RUN
from .state import require


class QACommitIntent:
    def __init__(self, path, tx):
        require(isinstance(tx, MasterCloneTransaction), "INTENT_QA_TRANSACTION_REQUIRED")
        path = Path(path)
        require(not path.is_symlink() and path.parent.is_dir(), "INTENT_PRIVATE_PATH")
        if not path.exists():
            try:
                fd=os.open(path, os.O_CREAT|os.O_EXCL|os.O_WRONLY, 0o600)
            except FileExistsError:
                pass
            else:
                os.close(fd)
        require(path.is_file() and not path.is_symlink(), "INTENT_PRIVATE_PATH")
        if os.name!="nt":
            st=path.stat()
            require(st.st_uid==os.geteuid() and st.st_mode&0o077==0, "INTENT_PRIVATE_PATH")
        self.tx=tx
        self.db=sqlite3.connect(path, isolation_level=None, timeout=15)
        try:
            self.db.execute("PRAGMA journal_mode=DELETE")
            self.db.execute("PRAGMA synchronous=FULL")
            self.db.execute("BEGIN IMMEDIATE")
            self.db.execute("CREATE TABLE IF NOT EXISTS scope (k INTEGER PRIMARY KEY CHECK(k=1), pin TEXT NOT NULL)")
            self.db.execute("CREATE TABLE IF NOT EXISTS record (source TEXT PRIMARY KEY, entry TEXT NOT NULL,"
                            " state TEXT NOT NULL CHECK(state IN ('PENDING','OBSERVED')))")
            self.db.execute("CREATE TABLE IF NOT EXISTS attempt (source TEXT PRIMARY KEY,"
                            " epoch INTEGER NOT NULL CHECK(epoch > 0), writer TEXT NOT NULL)")
            self.db.execute("INSERT OR IGNORE INTO scope VALUES(1,?)",(tx.intent_scope,))
            require(self.db.execute("SELECT pin FROM scope WHERE k=1").fetchone()==(tx.intent_scope,),
                    "INTENT_SCOPE_MISMATCH")
            self.db.commit()
        except BaseException:
            self.db.close()
            raise

    def close(self):
        self.db.close()

    def _get(self, source):
        row=self.db.execute("SELECT entry,state FROM record WHERE source=?",(source,)).fetchone()
        require(row is not None, "INTENT_MISSING")
        return row

    def recover(self, source):
        encoded,state=self._get(source)
        entry=json.loads(encoded)
        require(entry.get("source")==source, "INTENT_CORRUPT")
        if not self.tx.observe_stage(entry):
            # A request might have arrived at the provider just before the
            # process died. Absence at this instant proves no safe retry.
            require(state!="OBSERVED", "INTENT_REMOTE_ROLLBACK")
            return "PENDING_NOT_OBSERVED"
        self.db.execute("UPDATE record SET state='OBSERVED' WHERE source=? AND entry=?",(source,encoded))
        return "OBSERVED_QA_ONLY"

    def stage_once(self, *, epoch, writer, receipt, manifest_bytes):
        require(type(epoch) is int and epoch>0 and type(writer) is str and _RUN.fullmatch(writer),
                "INTENT_INVALID_WRITER")
        entry,_=self.tx.validate_stage(receipt,manifest_bytes)
        source=entry["source"]
        encoded=json.dumps(entry,sort_keys=True,separators=(",",":"))
        first=False
        self.db.execute("BEGIN IMMEDIATE")
        try:
            row=self.db.execute("SELECT entry FROM record WHERE source=?",(source,)).fetchone()
            if row is not None:
                require(row==(encoded,), "INTENT_REBIND")
            else:
                require(self.db.execute("SELECT 1 FROM record WHERE state='PENDING'").fetchone() is None,
                        "INTENT_UNRESOLVED_PRIOR")
                self.db.execute("INSERT INTO record VALUES(?,?,'PENDING')",(source,encoded))
                self.db.execute("INSERT INTO attempt VALUES(?,?,?)",(source,epoch,writer))
                first=True
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise
        if first:
            # Unknown response or hard stop leaves PENDING preserved; a
            # ordinary recovery is always by observation.
            self.tx.stage(epoch=epoch,writer=writer,receipt=receipt,manifest_bytes=manifest_bytes)
        return self.recover(source)


    def retry_after_fence(self, *, expected_epoch, new_writer, receipt, manifest_bytes):
        """QA only. A durable new attempt may send once, at a new epoch only."""
        entry,_=self.tx.validate_stage(receipt,manifest_bytes)
        source=entry["source"]
        encoded=json.dumps(entry,sort_keys=True,separators=(",",":"))
        self.db.execute("BEGIN IMMEDIATE")
        try:
            stored,state=self._get(source)
            require(stored==encoded, "INTENT_REBIND")
            if state=="OBSERVED":
                require(self.tx.observe_stage(entry), "INTENT_REMOTE_ROLLBACK")
                observed=True
            else:
                previous=self.db.execute("SELECT epoch FROM attempt WHERE source=?",(source,)).fetchone()
                require(previous is not None, "INTENT_LEGACY_HOLD")
                observed=self.tx.fence_absent_stage(entry,prior_epoch=previous[0],
                                                    expected_epoch=expected_epoch,new_writer=new_writer)
                if observed:
                    self.db.execute("UPDATE record SET state='OBSERVED' WHERE source=?",(source,))
                else:
                    self.db.execute("UPDATE attempt SET epoch=?, writer=? WHERE source=?",
                                    (expected_epoch+1,new_writer,source))
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise
        if observed:
            return "OBSERVED_QA_ONLY"
        self.tx.stage(epoch=expected_epoch+1,writer=new_writer,receipt=receipt,manifest_bytes=manifest_bytes)
        return self.recover(source)
