"""Prove the installed Codex streams call usage using an offline Responses stub."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import tempfile
from threading import Event, Thread

from codex_usage import LIVE_FLAGS, run_live
from context_bench import PreflightError, cli_env

PROBE_ERROR = "Codex per-call usage cannot be read during a run"
PROBE_TOTAL = 20


class ProbeServer(ThreadingHTTPServer):
    def __init__(self):
        super().__init__(("127.0.0.1", 0), ProbeHandler)
        self.first_response = Event()
        self.release = Event()


class ProbeHandler(BaseHTTPRequestHandler):
    def log_message(self, *_args) -> None:
        pass

    def do_POST(self) -> None:
        self.rfile.read(int(self.headers.get("Content-Length", "0")))
        if self.path != "/v1/responses":
            self.send_error(404)
            return
        if self.server.first_response.is_set():
            # A second call cannot finish. The harness must see the first call
            # before exec can produce its final turn summary.
            self.server.release.wait(15)
            return
        self.server.first_response.set()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        call = {"type": "function_call", "name": "shell_command", "arguments": '{"command":"true"}',
                "call_id": "call_bench_probe", "id": "fc_bench_probe"}
        usage = {"input_tokens": 25, "input_tokens_details": {"cached_tokens": 10},
                 "output_tokens": 5, "output_tokens_details": {"reasoning_tokens": 1}, "total_tokens": 30}
        self.emit("response.created", response={"id": "resp_bench_probe"})
        self.emit("response.output_item.done", item=call)
        self.emit("response.completed", response={"id": "resp_bench_probe", "usage": usage})

    def emit(self, kind: str, **fields) -> None:
        self.wfile.write(("data: " + json.dumps({"type": kind, **fields}) + "\n\n").encode())
        self.wfile.flush()


def probe_live_usage(cli: str) -> None:
    try:
        with tempfile.TemporaryDirectory(prefix="spec-codex-usage-") as scratch, ProbeServer() as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                check_probe(cli, Path(scratch), server.server_port)
            finally:
                server.release.set()
                server.shutdown()
                thread.join()
    except (OSError, subprocess.SubprocessError) as exc:
        raise PreflightError(PROBE_ERROR) from exc


def check_probe(cli: str, home: Path, port: int) -> None:
    env = cli_env(home, cli)
    env["NO_PROXY"] = "127.0.0.1"
    (home / "tmp").mkdir()
    (home / ".codex").mkdir()
    provider = "model_providers.bench_probe"
    command = [
        cli, "exec", "--json", "--skip-git-repo-check", "--ignore-rules", *LIVE_FLAGS,
        "-m", "gpt-5", "-c", 'model_provider="bench_probe"', "-c", f'{provider}.name="Probe"',
        "-c", f'{provider}.base_url="http://127.0.0.1:{port}/v1"',
        "-c", f"{provider}.request_max_retries=0", "-c", f"{provider}.stream_max_retries=0",
        "-c", 'approval_policy="never"', "-c", 'web_search="disabled"', "Check live usage.",
    ]
    _, _, exit_code, stopped, usage = run_live(command, home, env, 12, PROBE_TOTAL)
    if (exit_code is None or not stopped or not usage.get("ceiling_interrupted_live")
            or usage["total_tokens"] != PROBE_TOTAL):
        raise PreflightError(PROBE_ERROR)
