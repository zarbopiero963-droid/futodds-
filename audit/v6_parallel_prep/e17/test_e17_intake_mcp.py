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
