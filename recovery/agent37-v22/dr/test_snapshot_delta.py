import unittest
import snapshot_delta as s

def snapshot(nxt, fork=False):
    a={s.BASE[0]:b"fixture profile",s.BASE[1]:b"fixture inventory"}
    prev={}
    journals={}
    raw={}
    for i in range(13,nxt):
        r,m=s.members(i)
        raw[m]=s.canonical({"previous":prev,"fixture":i,"fork":fork and i==13})
        prev={"size":len(raw[m]),"sha256":s.sha(raw[m]),"drive_id":f"test-{i}"}
        raw[r]=s.canonical({"status":"VERIFIED","manifest":prev})
        journals[r.split("/")[0]]=s.sha(str(i).encode())
    profile,inventory,seed=(s.sha(a[s.BASE[0]]),s.sha(a[s.BASE[1]]),s.sha(raw[s.members(13)[0]]))
    p={"binding":s.sha(s.canonical({"profile":profile,"inventory":inventory,"seed_receipt":seed})),
       "next":nxt,"predecessor_receipt":s.sha(raw[s.members(nxt-1)[0]])}
    a[s.CURSOR]=s.canonical({"payload":p,"sha256":s.sha(s.canonical(p))})
    for i in range(13,nxt):
        for name in s.members(i):
            a[name]=raw[name]
    a[s.INDEX]=s.canonical({"schema":s.SCHEMA,"deployed_commit":"fixture",
      "next_inventory_index":nxt,"sealed_staging_days":nxt-13,"profile_sha256":profile,
      "inventory_sha256":inventory,"seed_receipt_sha256":seed,
      "cursor_sha256":s.sha(a[s.CURSOR]),"journal_verified_sha256":journals,
      "last_sealed_source":s.members(nxt-1)[0].split("/")[0]+".parquet",
      "next_source":(s.members(nxt)[0].split("/")[0]+".parquet") if nxt<437 else None,
      "files":{k:{"size":len(v),"sha256":s.sha(v)} for k,v in a.items()}})
    return s._tar(a)

def encode(a,b): return s.encode(a,b,previous_pin=s.sha(a),current_pin=s.sha(b))
def apply(a,b): return s.apply(a,b,previous_pin=s.sha(a),delta_pin=s.sha(b))

class TestDelta(unittest.TestCase):
    def test_exact_cold_rebuild_multiple_days(self):
        a,b,c=map(snapshot,(14,15,16))
        d,e=encode(a,b),encode(b,c)
        self.assertEqual(apply(apply(a,d),e),c)
        self.assertEqual(encode(a,b),d)

    def test_gap_fork_duplication_and_out_of_order(self):
        a,b,c=map(snapshot,(14,15,16))
        for candidate in (snapshot(15,True),a,c):
            with self.assertRaises(ValueError):
                encode(a,candidate)
        with self.assertRaises(ValueError):
            apply(a,encode(b,c))

    def test_bad_external_hash(self):
        a,b=map(snapshot,(14,15))
        d=encode(a,b)
        with self.assertRaises(ValueError):
            s.apply(a,d,previous_pin=s.sha(a),delta_pin="0"*64)
        with self.assertRaises(ValueError):
            s.encode(a,b,previous_pin=s.sha(a),current_pin="0"*64)

    def test_cursor_pin_or_companion_bytes_tampering(self):
        a,b=map(snapshot,(14,15))
        d=s.parse(encode(a,b))
        d["current_cursor"]="0"*64
        with self.assertRaises(ValueError):
            apply(a,s.canonical(d))
        d=s.parse(encode(a,b))
        d["members"][s.INDEX]=d["members"][s.CURSOR]
        with self.assertRaises(ValueError):
            apply(a,s.canonical(d))

    def test_rejects_noncanonical_archive_custody(self):
        a,b=map(snapshot,(14,15))
        with self.assertRaises(ValueError):
            encode(a,b+b"trailing")

if __name__=="__main__":
    unittest.main()
