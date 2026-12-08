import hashlib
import unittest

import httpx
from agent37_v2.drive_v2_cas import PinnedRecordCAS
from dr_drive_v2_tip_qa import QAPinnedTipPort
from dr_remote_tip_qa import TipConflict


def h(i):
    return hashlib.sha256(str(i).encode()).hexdigest()


ANCHOR = dict(generation=121, cursor_sha256=h(121), previous_cursor_sha256=h(120),
              object_id="firstDelta", artifact_sha256=h("first"), size=112)
NEXT = dict(generation=122, cursor_sha256=h(122), previous_cursor_sha256=h(121),
            object_id="secondDelta", artifact_sha256=h("second"), size=115)


class QA(unittest.TestCase):
    def setUp(self):
        self.body, self.tag, self.events = b"", '"0"', []
        self.put_behavior = None
        self.pin = dict(file_id="qaTip", folder_id="qaFolder", title="QA backup tip")
        self.r = self.client("reader")
        self.w = self.client("writer")
        self.port = QAPinnedTipPort(reader=self.r, writer=self.w, record_id="qaTip",
                                    folder_id="qaFolder", title="QA backup tip", chain=h("chain"))
        self.body = self.port._encode(ANCHOR)

    def client(self, name):
        client = PinnedRecordCAS(**self.pin, access_token=lambda: name,
                                 transport=httpx.MockTransport(self.http))
        self.addCleanup(client.close)
        return client

    def http(self, req):
        method = req.method
        role = req.headers["authorization"].split()[1]
        self.events.append((role, method))
        if method == "PUT":
            self.assertEqual(role, "writer")
            self.assertEqual(req.headers["if-match"], self.tag)
            if self.put_behavior == "lose":
                self.body, self.tag = self.port._encode(dict(NEXT, object_id="rival")), '"rival"'
                return httpx.Response(412)
            self.body, self.tag = req.content, '"1"'
            if self.put_behavior == "timeout":
                raise httpx.ReadTimeout("unknown commit", request=req)
            return httpx.Response(200, json={"id": "qaTip"})
        self.assertEqual(method, "GET")
        if req.url.params.get("alt") == "media":
            return httpx.Response(200, content=self.body)
        return httpx.Response(200, json=dict(id="qaTip", title="QA backup tip",
                              etag=self.tag, parents=[{"id": "qaFolder"}], ownedByMe=True,
                              fileSize=str(len(self.body)), labels={"trashed": False},
                              md5Checksum=hashlib.md5(self.body, usedforsecurity=False).hexdigest()))

    def test_roundtrip_exact_success_reads_via_separate_client(self):
        self.assertEqual(self.port.read_tip(), ANCHOR)
        self.assertIsNone(self.port.compare_and_set(ANCHOR, NEXT))
        self.assertEqual(self.port.read_tip(), NEXT)
        self.assertEqual(self.events[-3:], [("reader", "GET")]*3)
        self.assertEqual(self.events.count(("writer","PUT")), 1)

    def test_412_and_old_expected_replay_do_not_overwrite_winner(self):
        self.put_behavior = "lose"
        self.assertIsNone(self.port.compare_and_set(ANCHOR, NEXT))
        self.assertEqual(self.port.read_tip(), dict(NEXT, object_id="rival"))
        self.port.compare_and_set(ANCHOR, NEXT)
        self.assertEqual(self.events.count(("writer","PUT")), 1)

    def test_ambiguous_committed_timeout_requires_independent_confirmation(self):
        self.put_behavior = "timeout"
        self.assertIsNone(self.port.compare_and_set(ANCHOR, NEXT))
        self.assertEqual(self.port.read_tip(), NEXT)
        self.port.compare_and_set(ANCHOR, NEXT)
        self.assertEqual(self.events.count(("writer","PUT")), 1)

    def test_stale_same_cursor_different_bytes_stops_before_put(self):
        self.body = self.port._encode(dict(ANCHOR, artifact_sha256=h("other")))
        self.assertIsNone(self.port.compare_and_set(ANCHOR, NEXT))
        self.assertNotIn(("writer", "PUT"), self.events)

    def test_envelope_scope_chain_and_canonical_bytes(self):
        original = self.body
        for spoof in (original+b"\n", b'{"a":1,'+original[1:],
                      original.replace(h("chain").encode(),h("other").encode()),
                      original.replace(b"ISOLATED_BACKUP_QA_ONLY",b"PRODUCTION"),
                      b'{"chain":"duplicate",'+original[1:]):
            with self.subTest(spoof=spoof), self.assertRaises(TipConflict):
                self.body = spoof
                self.port.read_tip()
        self.assertNotIn(("writer", "PUT"), self.events)

    def test_noncontiguous_no_network(self):
        for proposed in (dict(NEXT,generation=123), dict(NEXT,previous_cursor_sha256=h(119)),
                         dict(NEXT,object_id="firstDelta"), dict(NEXT,object_id="qaTip")):
            with self.subTest(proposed=proposed), self.assertRaises(ValueError):
                self.port.compare_and_set(ANCHOR,proposed)
        self.assertEqual(self.events, [])

    def test_clients_cannot_alias_or_use_different_pins(self):
        for override in (dict(writer=self.r), dict(record_id="other"), dict(folder_id="other")):
            with self.assertRaises(ValueError):
                QAPinnedTipPort(**(dict(reader=self.r,writer=self.w,record_id="qaTip",
                                       folder_id="qaFolder",title="QA backup tip",chain=h("chain"))
                                    | override))
