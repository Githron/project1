"""Run after approved `npm ci` on an offline, supported Linux runner with loopback."""
import json
import os
import platform
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run():
    if sys.flags.optimize:
        raise SystemExit("Assertions required; omit -O")
    glibc = os.confstr("CS_GNU_LIBC_VERSION") if sys.platform == "linux" else ""
    if not glibc or not glibc.startswith("glibc ") or tuple(map(int, glibc.split()[1].split("."))) < (2, 35):
        raise SystemExit("Supported glibc Linux required")
    cli = ROOT / "node_modules/.bin/wrangler"
    if not cli.is_file():
        raise SystemExit("Blocked: project-local pinned Wrangler not installed")
    from media import synthetic, check_webp
    version = json.loads((ROOT / "node_modules/wrangler/package.json").read_text())["version"]
    if version != "4.173.1":
        raise SystemExit("Incorrect Wrangler version")
    with tempfile.TemporaryDirectory(prefix="dg73a-") as temp:
        directory = Path(temp)
        for name in ["probe.mjs", "bounded.mjs"]:
            shutil.copyfile(ROOT / name, directory / name)
        config = {"name":"dg73a-local-only", "main":"probe.mjs", "compatibility_date":"2026-12-08",
                  "d1_databases":[{"binding":"DB","database_name":"fixture",
                                   "database_id":"00000000-0000-4000-8000-000000000001","remote":False}],
                  "r2_buckets":[{"binding":"BUCKET","bucket_name":"fixture","remote":False}],
                  "images":{"binding":"IMAGES","remote":False}}
        (directory / "wrangler.json").write_text(json.dumps(config))
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        origin = f"http://127.0.0.1:{port}"
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

        def request(path, body=None):
            req = urllib.request.Request(origin + path, data=body)
            with opener.open(req, timeout=10) as response:
                data = response.read(5*2**20 + 1)
                assert len(data) <= 5*2**20
                return data

        env = {"HOME":temp, "PATH":os.environ["PATH"], "WRANGLER_SEND_METRICS":"false", "CI":"1"}
        process = subprocess.Popen([str(cli), "dev", "--config", "wrangler.json", "--local",
                                    "--ip", "127.0.0.1", "--port", str(port), "--inspector-port", "0",
                                    "--persist-to", str(directory / "state")],
                                   env=env, cwd=temp, start_new_session=True,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(120):
                if process.poll() is not None:
                    raise RuntimeError("Wrangler exited during startup")
                try:
                    if request("/health") == b"ready":
                        break
                except urllib.error.URLError:
                    time.sleep(0.25)
            else:
                raise RuntimeError("Loopback health check timed out")
            assert json.loads(request("/batch", b"")) == {"rejected":True, "revision":1}
            print("Local D1: stale assertion rejected; revision after batch rollback = 1", flush=True)
            assert request("/image", synthetic()) == b"pair written"
            print("Local Images: two WebP responses within caps; both local R2 PUTs completed", flush=True)
            for variant, cap in [("thumb", 2**20), ("display", 5*2**20)]:
                data = request("/" + variant)
                check_webp(data, (48, 96), cap)
                print(f"Local R2: {variant} readback, {len(data)} B, validated still 48x96 WebP", flush=True)
            print(f"{platform.machine()} {glibc}: D1 late-failure rollback, local Images and R2 readback passed")
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()


if __name__ == "__main__":
    run()
