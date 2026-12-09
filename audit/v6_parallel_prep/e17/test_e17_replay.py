from copy import deepcopy
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from e17_replay import (
    MAX_FRAME_BYTES, MAX_FRAMES, MAX_RESPONSE_BYTES, MAX_SNAPSHOT_BYTES,
    PROTOCOL, TOOL, ReplayError, ReplaySnapshot, demo_snapshot, read_snapshot_file, serve,
)


def records():
    doc = json.loads(demo_snapshot()[0])
    missing = deepcopy(doc["records"][0])
    missing.update(match_id="SYNTHETIC-MISSING", status="MISSING", reason="MISSING_MODEL",
                   model_sha256=None, probabilities=None)
    doc["records"].append(missing)
    return doc


def pinned(doc):
    payload = json.dumps(doc).encode()
    return payload, sha256(payload).hexdigest()


def query(**patch):
    return {"match_id": "SYNTHETIC-DEMO", "market": "1X2_FT",
            "cutoff_utc": "2025-01-03T14:59:00Z"} | patch


def request(rid, method, params=None):
    value = {"jsonrpc": "2.0", "id": rid, "method": method}
    if params is not None:
        value["params"] = params
    return json.dumps(value).encode() + b"\n"


def handshake():
    return request(1, "initialize", {"protocolVersion": PROTOCOL, "capabilities": {},
                                      "clientInfo": {"name": "synthetic-test", "version": "0.1.0"}}) + (
        b'{"jsonrpc":"2.0","method":"notifications/initialized"}\n'
    )


def call(rid, args, tool=TOOL):
    return request(rid, "tools/call", {"name": tool, "arguments": args})


def exchange(frames):
    snapshot = ReplaySnapshot(*pinned(records()))
    sink = io.BytesIO()
    serve(io.BytesIO(frames), sink, snapshot)
    return [json.loads(row) for row in sink.getvalue().splitlines()]


class McpOutputSchemaTests(unittest.TestCase):
    def test_discovery_advertises_closed_synthetic_provenance(self):
        _, listed = exchange(handshake() + request(2, "tools/list"))
        tool = listed["result"]["tools"][0]
        self.assertEqual(tool["name"], TOOL)
        schema = tool["outputSchema"]
        self.assertEqual(schema["type"], "object")
        self.assertFalse(schema["additionalProperties"])
        self.assertIs(schema["properties"]["provider_pit_verified"]["const"], False)
        self.assertEqual(schema["properties"]["scope"]["const"], "SYNTHETIC_PRE_MATCH_REPLAY")
        self.assertLessEqual(len(json.dumps(listed, separators=(",", ":")).encode()) + 1,
                             MAX_RESPONSE_BYTES)

    def test_all_lookup_states_keep_compatible_structured_and_text_output(self):
        _, listed, *calls = exchange(
            handshake() + request(2, "tools/list") +
            call(3, query()) + call(4, query(match_id="SYNTHETIC-MISSING")) +
            call(5, query(match_id="SYNTHETIC-UNKNOWN"))
        )
        schema = listed["result"]["tools"][0]["outputSchema"]
        branches = {b["properties"]["availability"]["const"]: b["properties"]["record"]
                    for b in schema["oneOf"]}
        self.assertEqual(set(branches), {"TECHNICAL", "MISSING", "NOT_FOUND"})
        for response, state in zip(calls, ("TECHNICAL", "MISSING", "NOT_FOUND"), strict=True):
            result = response["result"]
            payload = result["structuredContent"]
            self.assertEqual(set(payload), set(schema["required"]))
            self.assertEqual(payload, json.loads(result["content"][0]["text"]))
            self.assertEqual(payload["availability"], state)
            self.assertIs(payload["provider_pit_verified"], False)
            if state == "NOT_FOUND":
                self.assertIsNone(payload["record"])
                self.assertEqual(branches[state]["type"], "null")
            else:
                record = payload["record"]
                self.assertEqual(record["status"], branches[state]["properties"]["status"]["const"])
                self.assertEqual(set(record), set(schema["properties"]["record"]["anyOf"][0]["required"]))
                if state == "MISSING":
                    self.assertIsNone(record["probabilities"])


class ReplaySnapshotTests(unittest.TestCase):
    def test_snapshot_feature_availability_is_strictly_before_cutoff(self):
        for index in range(len(records()["records"])):
            for timestamp, accepted in (
                ("2025-01-03T14:58:59.999999Z", True),
                ("2025-01-03T14:59:00Z", False),
                ("2025-01-03T14:59:00.0Z", False),
                ("2025-01-03T14:59:00.000001Z", False),
            ):
                with self.subTest(index=index, timestamp=timestamp):
                    doc = records()
                    doc["records"][index]["latest_feature_available_utc"] = timestamp
                    if accepted:
                        ReplaySnapshot(*pinned(doc))
                    else:
                        with self.assertRaisesRegex(ReplayError, "invalid fixture record"):
                            ReplaySnapshot(*pinned(doc))

    def test_exact_pinned_replay_is_deterministic_and_non_mutating(self):
        raw, pin = pinned(records())
        snapshot = ReplaySnapshot(raw, pin)
        original = snapshot.lookup(query())
        first = snapshot.lookup(query())
        first["record"]["probabilities"]["home"] = 0.0
        self.assertEqual(snapshot.lookup(query()), original)
        self.assertEqual(original["availability"], "TECHNICAL")
        self.assertEqual(original["snapshot_sha256"], pin)
        self.assertEqual(original["record"]["validation"], "NOT_VALIDATED")
        self.assertFalse(original["provider_pit_verified"])

    def test_missing_and_no_record_are_distinct(self):
        snapshot = ReplaySnapshot(*pinned(records()))
        missing = snapshot.lookup(query(match_id="SYNTHETIC-MISSING"))
        self.assertIsNone(missing["record"]["probabilities"])
        self.assertEqual(missing["availability"], "MISSING")
        absent = snapshot.lookup(query(cutoff_utc="2025-01-03T14:59:01Z"))
        self.assertEqual(absent["availability"], "NOT_FOUND")
        self.assertIsNone(absent["record"])

    def test_duplicate_equivalent_instants_rejected(self):
        doc = records()
        row = dict(doc["records"][0], cutoff_utc="2025-01-03T14:59:00.0Z")
        doc["records"].append(row)
        with self.assertRaisesRegex(ReplayError, "duplicate"):
            ReplaySnapshot(*pinned(doc))

    def test_reject_live_and_missing_technical_provenance(self):
        for patch in ({"mode": "LIVE"}, {"match_id": "NOT-A-FIXTURE"},
                      {"dataset_sha256": None}, {"latest_feature_available_utc": "2025-01-03T15:00:00Z"}):
            doc = records()
            doc["records"][0].update(patch)
            with self.subTest(patch=patch), self.assertRaises(ReplayError):
                ReplaySnapshot(*pinned(doc))

    def test_version_cannot_expand_a_replay_record_to_snapshot_size(self):
        doc = records()
        doc["records"][0]["engine_version"] = "1." + ("2" * 450_000) + ".3"
        raw, pin = pinned(doc)
        self.assertLess(len(raw), MAX_SNAPSHOT_BYTES)
        with self.assertRaisesRegex(ReplayError, "invalid fixture record"):
            ReplaySnapshot(raw, pin)
        doc["records"][0]["engine_version"] = "111111.222222.333333"
        snapshot = ReplaySnapshot(*pinned(doc))
        self.assertEqual(snapshot.lookup(query())["record"]["engine_version"],
                         "111111.222222.333333")

    def test_operator_snapshot_reads_regular_files_and_rejects_an_open_pipe(self):
        path = Path(json.__file__)
        self.assertEqual(read_snapshot_file(path), path.read_bytes())
        read_fd, write_fd = os.pipe()
        try:
            with self.assertRaisesRegex(ReplayError, "bounded regular file"):
                read_snapshot_file(Path(f"/proc/self/fd/{read_fd}"))
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_operator_rejects_over_limit_stat_before_read(self):
        with patch("e17_replay.MAX_SNAPSHOT_BYTES", 1):
            with self.assertRaisesRegex(ReplayError, "bounded regular file"):
                read_snapshot_file(Path(json.__file__))

    def test_size_and_digest_qualified_before_loading(self):
        raw, pin = pinned(records())
        with self.assertRaisesRegex(ReplayError, "digest mismatch"):
            ReplaySnapshot(raw + b"\n", pin)
        with self.assertRaisesRegex(ReplayError, "snapshot size"):
            ReplaySnapshot(b" " * (MAX_SNAPSHOT_BYTES + 1), pin)


class StdioReplayTests(unittest.TestCase):
    def test_operator_snapshot_roundtrip_pins_provenance_and_refuses_unproved_time(self):
        frames = handshake() + request(2, "tools/list") + call(3, query()) + call(
            4, query(cutoff_utc="2025-01-03T14:59:01Z"))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.json"
            args = [sys.executable, "-E", "-s", "-B", str(Path(__file__).with_name("e17_replay.py")),
                    "--snapshot", str(path)]

            def run(pin):
                return subprocess.run(args + ["--sha256", pin], input=frames,
                                      capture_output=True, timeout=5)

            doc = records()
            row = doc["records"][0]
            row.update(dataset_sha256="c" * 64, model_sha256="d" * 64, engine_version="2.4.6")
            raw, pin = pinned(doc)
            path.write_bytes(raw)
            proc = run(pin)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            init, discovery, hit, miss = [json.loads(line) for line in proc.stdout.splitlines()]
            self.assertEqual(init["result"]["protocolVersion"], PROTOCOL)
            self.assertEqual([x["name"] for x in discovery["result"]["tools"]], [TOOL])
            result = hit["result"]["structuredContent"]
            self.assertEqual(result["snapshot_sha256"], pin)
            self.assertIs(result["provider_pit_verified"], False)
            for key in ("dataset_sha256", "model_sha256", "engine_version", "cutoff_utc"):
                self.assertEqual(result["record"][key], row[key])
            self.assertEqual(miss["result"]["structuredContent"]["availability"], "NOT_FOUND")

            path.write_bytes(raw + b"\n")
            tampered = run(pin)
            self.assertEqual((tampered.returncode, tampered.stdout), (2, b""))
            for missing_or_future in (None, "2025-01-03T14:59:01Z"):
                with self.subTest(latest=missing_or_future):
                    row["latest_feature_available_utc"] = missing_or_future
                    invalid, invalid_pin = pinned(doc)
                    path.write_bytes(invalid)
                    denied = run(invalid_pin)
                    self.assertEqual((denied.returncode, denied.stdout), (2, b""))

    def test_initialize_discover_and_lookup_roundtrip(self):
        responses = exchange(handshake() + request(2, "tools/list") +
                             call(3, query()) + call(4, query()))
        self.assertEqual(len(responses), 4)
        self.assertEqual(responses[0]["result"]["protocolVersion"], PROTOCOL)
        [tool] = responses[1]["result"]["tools"]
        self.assertEqual(tool["name"], TOOL)
        self.assertIs(tool["annotations"]["readOnlyHint"], True)
        self.assertIs(tool["inputSchema"]["additionalProperties"], False)
        result = responses[2]["result"]
        self.assertFalse(result["isError"])
        self.assertEqual(json.loads(result["content"][0]["text"]), result["structuredContent"])
        self.assertEqual(result, responses[3]["result"])

    def test_gate_requires_initialized_notification(self):
        frames = request(0, "tools/list") + handshake().splitlines(keepends=True)[0] + call(2, query())
        first, init, call_reply = exchange(frames)
        self.assertEqual(first["error"]["code"], -32002)
        self.assertEqual(init["result"]["protocolVersion"], PROTOCOL)
        self.assertEqual(call_reply["error"]["code"], -32002)

    def test_mutation_and_extraneous_inputs_fail_without_echo(self):
        frames = handshake() + request(2, "write", {"secret": "sensitive-fixture"}) + (
            call(3, query(), tool="private_export") +
            call(4, query(private_token="sensitive-fixture")) +
            call(5, query(cutoff_utc="2025-01-03T14:59:00+02:00"))
        )
        _, *rejected = exchange(frames)
        self.assertEqual([x["error"]["code"] for x in rejected], [-32601, -32602, -32602, -32602])
        self.assertNotIn("sensitive-fixture", str(rejected))

    def test_oversized_frame_terminates_session(self):
        responses = exchange(b" " * MAX_FRAME_BYTES + b"\n" + handshake())
        self.assertEqual(len(responses), 1)
        self.assertEqual(responses[0]["error"]["code"], -32600)

    def test_total_frame_limit_includes_handshake_and_notifications(self):
        setup = handshake() + request(2, "tools/list")
        next_call = call(3, query())
        first_excess = call(4, query())
        reader = io.BytesIO(setup + next_call * (MAX_FRAMES - 3) + first_excess)
        sink = io.BytesIO()
        serve(reader, sink, ReplaySnapshot(*pinned(records())))
        output = sink.getvalue()
        frames = output.splitlines(keepends=True)
        self.assertEqual(len(frames), MAX_FRAMES - 1)  # initialized has no response
        self.assertTrue(all(len(frame) <= MAX_RESPONSE_BYTES for frame in frames))
        self.assertLessEqual(len(output), MAX_FRAMES * MAX_RESPONSE_BYTES)
        self.assertEqual(reader.read(), first_excess)

    def test_response_cap_replaces_oversize_payload_with_fixed_error(self):
        import e17_replay as adapter
        original_encode = adapter._encode

        def expanded_encoding(value):
            if type(value) is dict and "result" in value and "structuredContent" in value["result"]:
                return b"x" * (MAX_RESPONSE_BYTES + 1)
            return original_encode(value)

        with patch.object(adapter, "_encode", side_effect=expanded_encoding):
            _, reply = exchange(handshake() + call(2, query()))
        self.assertEqual(reply["error"], {"code": -32003, "message": "Response too large"})

    def test_malformed_json_and_duplicates_are_rejected(self):
        frames = b'{bad json}\n{"jsonrpc":"2.0","method":"ping","id":1,"id":2}\n'
        self.assertEqual([r["error"]["code"] for r in exchange(frames)], [-32700, -32700])


if __name__ == "__main__":
    unittest.main()
