import io
import json
import unittest

from e17_intake_mcp import Intake, TOOL, description
from e17_replay import serve


def run(intake, args):
    requests = [
        {"id": 0, "method": "initialize", "params": {"protocolVersion": "2025-11-25",
                                                       "capabilities": {}, "clientInfo": {}}},
        {"method": "notifications/initialized"},
        {"id": 1, "method": "tools/list"},
        {"id": 2, "method": "tools/call", "params": {"name": TOOL, "arguments": args}},
    ]
    stream = io.BytesIO(b"".join(json.dumps({"jsonrpc": "2.0", **r}).encode() + b"\n" for r in requests))
    output = io.BytesIO()
    serve(stream, output, intake, tool_description=description, server_name="test")
    return [json.loads(r) for r in output.getvalue().splitlines()]


class IntakeMcpTest(unittest.TestCase):
    def test_only_exact_card_and_no_client_path(self):
        calls = []
        service = Intake("/private", "a" * 64, lambda *args: calls.append(args))
        reply = run(service, {"source_ordinal": 0})
        self.assertEqual(reply[1]["result"]["tools"][0]["name"], TOOL)
        self.assertTrue(reply[1]["result"]["tools"][0]["annotations"]["readOnlyHint"])
        self.assertEqual(reply[2]["result"]["structuredContent"]["status"], "NOT_FOUND")
        self.assertEqual(len(calls), 1)
        for args in ({"source_ordinal": True}, {"source_ordinal": -1},
                     {"source_ordinal": 0, "directory": "/anywhere"}):
            self.assertEqual(run(service, args)[2]["error"]["code"], -32602)
        self.assertEqual(len(calls), 1)

    def test_ledger_errors_do_not_leak_path(self):
        def fail(*args):
            raise ValueError("private path")
        reply = run(Intake("/private", "a" * 64, fail), {"source_ordinal": 12})
        self.assertNotIn("private path", json.dumps(reply))
        self.assertEqual(reply[2]["error"]["code"], -32602)

    def test_quality_and_observation_bound_separately(self):
        pin = "a" * 64
        card = {"scope": "INTAKE", "source_sha256": pin, "source_ordinal": 0, "scheduled_utc": None,
                "opaque_provisional_fixture": None, "opaque_source_locator": None, "block_sha256": "b"*64,
                "flags": 0, "canonical_fixture_verified": False, "predictive_availability_attested": False}
        quality = {"scope": "NORMALIZED_PREMATCH_ONLY__ORIGINAL_NOT_COMPARED", "source_sha256": pin,
                   "source_ordinal":0, "columns": 576, "quality_block_sha256": "c"*64,
                   "quality": {"null": ["private_field"]}}
        observation = {"scope": "DESCRIPTIVE_PL10_ROW_ONLY_UNAUTHENTICATED_OUTCOME",
                       "source_sha256": pin, "row_ordinal": 0, "intake_block_sha256":"b"*64,
                       "provider_authenticated": False, "predictive": False}
        svc=Intake("/private",pin,lambda *args:card,quality=lambda i:quality,observations=lambda i:observation)
        result=run(svc,{"source_ordinal":0})[2]["result"]["structuredContent"]
        self.assertEqual(result["status"],"INTAKE_WITH_DESCRIPTIVE_EVIDENCE")
        self.assertEqual(result["completeness"]["counts"],{"null":1})
        self.assertNotIn("private_field",json.dumps(result))
        observation["intake_block_sha256"]="c"*64
        self.assertEqual(run(svc,{"source_ordinal":0})[2]["error"]["code"],-32602)
