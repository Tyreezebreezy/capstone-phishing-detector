"""Black-box check of the built executable: py -3 packaging/smoke_test.py dist/PhishingDetector.exe

Runs the exe from an empty folder with no Python on PATH, using synthetic input only.
"""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parent.parent
opener = build_opener(ProxyHandler({}))


def call(base, path, data=None, headers=None):
    try:
        with opener.open(Request(base + path, data=data, headers=headers or {}), timeout=5) as r:
            return r.status, r.headers, r.read()
    except HTTPError as exc:
        with exc:
            return exc.code, exc.headers, exc.read()


def main(exe_path):
    exe = str(Path(exe_path).resolve())
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    windows = os.environ.get("SystemRoot", r"C:\Windows")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PYTHON")}
    env["PATH"] = rf"{windows}\System32;{windows}"
    command = [exe, "--no-browser", "--port", str(port)]

    with tempfile.TemporaryDirectory(prefix="smoke test ", ignore_cleanup_errors=True) as cwd:
        server = subprocess.Popen(command, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(100):
                try:
                    call(base, "/")
                    break
                except (URLError, OSError):
                    assert server.poll() is None, "executable exited during startup"
                    time.sleep(0.2)

            for path, kind, source in (("/", "text/html", "index.html"),
                                       ("/styles.css", "text/css", "styles.css"),
                                       ("/app.js", "text/javascript", "app.js")):
                status, headers, body = call(base, path)
                assert status == 200 and headers.get_content_type() == kind, (path, status)
                assert body == (ROOT / "web" / source).read_bytes(), f"{path} differs from web/{source}"
                assert "default-src 'self'" in headers["Content-Security-Policy"]
                assert headers["Cache-Control"] == "no-store"

            def analyze(endpoint, payload):
                raw = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
                kind = "application/octet-stream" if isinstance(payload, bytes) else "application/json"
                status, _, body = call(base, endpoint, raw, {"Content-Type": kind})
                assert status == 200, (endpoint, status, body)
                result = json.loads(body)["result"]
                reasons[:] = result["findings"]
                return result["score"], result["classification"]

            reasons = []

            url = "/api/analyze-url"
            assert analyze(url, {"url": "https://example.org"}) == (0, "NO INDICATORS FOUND")
            assert analyze(url, {"url": "http://example.org"}) == (1, "REVIEW RECOMMENDED")
            assert analyze(url, {"url": "http://192.0.2.10/login"}) == (4, "HIGH RISK")
            assert [r.split()[0] for r in reasons] == ["HTTP", "Destination", "URL"], reasons
            assert analyze(url, {"url": "javascript:alert(1)"}) == (0, "INVALID INPUT")
            # Non-ASCII host exercises the bundled IDNA codec.
            assert analyze(url, {"url": "https://bücher.example/"}) == (1, "REVIEW RECOMMENDED")
            assert analyze("/api/analyze-email", {"text": "Urgent: enter your password at http://192.0.2.10/login"}) == (7, "HIGH RISK")
            for name, expected in (("normal_email.eml", (0, "NO INDICATORS FOUND")),
                                   ("suspicious_email.eml", (10, "HIGH RISK"))):
                assert analyze("/api/analyze-email-file", (ROOT / "samples" / name).read_bytes()) == expected, name
            # reasons now holds the suspicious sample's findings.
            assert [r.split()[0] for r in reasons] == ["Urgency", "Message", "Displayed", "An"], reasons

            json_type = {"Content-Type": "application/json"}
            for endpoint, raw, headers, status in (
                    ("/api/analyze-email", b'{"text": "  "}', json_type, 400),
                    ("/api/analyze-email", b"not json", json_type, 400),
                    (url, b'{"url": "x"}', {"Content-Type": "text/plain"}, 400),
                    (url, json.dumps({"url": "a" * 4097}).encode(), json_type, 413),
                    ("/api/analyze-email-file", b"", {}, 400),
                    (url, b'{"url": "x"}', {**json_type, "Origin": "http://attacker.example"}, 403)):
                got = call(base, endpoint, raw, headers)[0]
                assert got == status, (endpoint, raw[:40], got, status)

            assert call(base, "/", headers={"Host": "attacker.example"})[0] == 403
            assert call(base, "/../launch.py")[0] == 404

            listening = [line.split()[1] for line in subprocess.check_output(["netstat", "-ano", "-p", "TCP"], text=True).splitlines()
                         if "LISTENING" in line and line.split()[1].endswith(f":{port}")]
            assert listening == [f"127.0.0.1:{port}"], listening

            second = subprocess.run(command, cwd=cwd, env=env, input="\n", capture_output=True, text=True, timeout=60)
            assert second.returncode == 1 and "Cannot start local server" in second.stderr, second
        finally:
            # One-file builds run as a bootloader plus a child; end both.
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(server.pid)], capture_output=True)
            server.wait(timeout=10)
        for attempt in range(50):
            try:
                with socket.socket() as s:
                    s.bind(("127.0.0.1", port))
                break
            except OSError:
                assert attempt < 49, f"port {port} still in use after shutdown"
                time.sleep(0.2)
    print(f"Smoke test passed for {exe}: assets, API scores and reasons, error responses, "
          "local-only binding, port conflict, port freed after shutdown.")


if __name__ == "__main__":
    main(sys.argv[1])
