"""Loopback + traversal + input guards for the Vision Gesture Control server.

Drives the REAL serving path (root server.py launcher -> src
VisionUIRequestHandler) on an ephemeral port (never :8089): Host
allowlisting, trusted-origin CORS echo, 1 MiB body caps, malformed-input
400s, static traversal rejection, generation-parameter clamps, and neutral
security banners.
"""
import http.client
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

from vision_gesture_control import ui_server as US

GUARD_PORT = 0


def _raw(method, target, host="127.0.0.1", origin=None, body=None):
    conn = http.client.HTTPConnection("127.0.0.1", GUARD_PORT, timeout=10.0)
    hdrs = {"Host": host}
    if origin is not None:
        hdrs["Origin"] = origin
    data = None
    if body is not None:
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        hdrs["Content-Type"] = "application/json"
        hdrs["Content-Length"] = str(len(data))
    try:
        conn.request(method, target, body=data, headers=hdrs)
        resp = conn.getresponse()
        payload = resp.read()
        headers = dict(resp.getheaders())
        status = resp.status
    except (BrokenPipeError, ConnectionResetError, http.client.HTTPException, OSError):
        status, payload, headers = "TRANSPORT-REFUSED", b"", {}
    conn.close()
    return status, headers, payload


class TestVisionHelpers(unittest.TestCase):
    def test_trusted_hosts(self):
        self.assertTrue(US._is_trusted_host("127.0.0.1:18237"))
        self.assertTrue(US._is_trusted_host("localhost"))
        self.assertTrue(US._is_trusted_host("[::1]:18237"))
        self.assertFalse(US._is_trusted_host("evil.example"))
        self.assertFalse(US._is_trusted_host("1.2.3.4"))
        self.assertFalse(US._is_trusted_host(""))
        self.assertFalse(US._is_trusted_host(None))

    def test_safe_rel(self):
        self.assertEqual(US._safe_rel("/index.html"), "index.html")
        self.assertEqual(US._safe_rel("/"), "")
        self.assertEqual(US._safe_rel("/../../etc/passwd"), "")
        self.assertEqual(US._safe_rel("/%2e%2e/%2e%2e/etc/passwd"), "")
        self.assertEqual(US._safe_rel("/C:/Windows/win.ini"), "")

    def test_clamp_num(self):
        self.assertEqual(US._clamp_num("5", int, 0, 1, 10, "k"), 5)
        self.assertEqual(US._clamp_num(None, int, 7, 1, 10, "k"), 7)
        with self.assertRaises(US._BadInput):
            US._clamp_num("lots", int, 0, 1, 10, "k")


class TestVisionLiveGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        global GUARD_PORT
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), US.VisionUIRequestHandler)
        GUARD_PORT = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()

    def req(self, *a, **k):
        return _raw(*a, **k)

    def test_evil_host_403(self):
        status, _, _ = self.req("GET", "/health", host="evil.example")
        self.assertEqual(status, 403)
        status, _, _ = self.req("POST", "/api/classify", host="8.8.8.8", body="{}")
        self.assertEqual(status, 403)

    def test_evil_origin_post_403(self):
        status, _, payload = self.req("POST", "/api/classify", origin="https://evil.example",
                                      body=json.dumps({"landmarks": []}))
        self.assertEqual(status, 403)
        self.assertIn(b"cross-origin", payload)

    def test_local_origin_post_ok(self):
        status, _, payload = self.req("POST", "/api/dwell", origin="http://127.0.0.1:3000",
                                      body=json.dumps({"x": 10, "y": 20, "duration_ms": 500, "elapsed_ms": 600}))
        self.assertEqual(status, 200)
        self.assertIn(b"dwell_state", payload)

    def test_oversized_body_413(self):
        status, _, _ = self.req("POST", "/api/classify",
                                body='{"landmarks": [' + "0," * 600_000 + "]}")
        self.assertIn(status, (413, "TRANSPORT-REFUSED"))

    def test_malformed_and_nondict_400(self):
        status, _, _ = self.req("POST", "/api/classify", body="{nope")
        self.assertEqual(status, 400)
        status, _, _ = self.req("POST", "/api/classify", body="[1,2]")
        self.assertEqual(status, 400)

    def test_bad_numeric_400(self):
        status, _, _ = self.req("POST", "/api/dwell",
                                body=json.dumps({"x": "lots", "y": 1}))
        self.assertEqual(status, 400)

    def test_landmark_cap_400(self):
        status, _, _ = self.req("POST", "/api/classify",
                                body=json.dumps({"landmarks": [{"x": 0, "y": 0, "z": 0}] * 1001}))
        self.assertEqual(status, 400)

    def test_static_traversal_safe(self):
        # SPA fallback serves index.html (200) for sanitized-away paths;
        # the invariant is zero /etc/passwd leakage, never the status code.
        # (Matches on 'root:x:' to avoid CSS ':root' false positives.)
        status, _, payload = self.req("GET", "/../../etc/passwd")
        self.assertIn(status, (200, 403, 404))
        self.assertNotIn(b"root:x:", payload)
        status, _, payload = self.req("GET", "/%2e%2e/%2e%2e/etc/passwd")
        self.assertIn(status, (200, 403, 404))
        self.assertNotIn(b"root:x:", payload)

    def test_banner_and_security_headers(self):
        status, headers, _ = self.req("GET", "/api/presets")
        self.assertEqual(status, 200)
        self.assertTrue(headers.get("Server", "").startswith("VisionGesture"))
        self.assertEqual(headers.get("Access-Control-Allow-Origin"), "http://127.0.0.1")
        self.assertEqual(headers.get("Vary"), "Origin")
        self.assertIn("nosniff", headers.get("X-Content-Type-Options", ""))
        self.assertIn("frame-ancestors", headers.get("Content-Security-Policy", ""))

    def test_trusted_origin_echoed(self):
        _, headers, _ = self.req("GET", "/health", origin="http://localhost:3000")
        self.assertEqual(headers.get("Access-Control-Allow-Origin"), "http://localhost:3000")


if __name__ == "__main__":
    unittest.main()
