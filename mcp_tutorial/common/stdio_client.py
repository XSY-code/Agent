"""用标准库实现的最小 MCP stdio 客户端，方便对照协议消息。"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from common.jsonrpc import dumps, loads, notification, request
from common.paths import SERVER_PATH

PROTOCOL_VERSION = "2025-11-25"


class McpError(RuntimeError):
    def __init__(self, payload: dict[str, Any]):
        self.payload = payload
        err = payload.get("error", {})
        super().__init__(f"{err.get('code')}: {err.get('message')}")


class StdioMcpClient:
    def __init__(self, server_path: Path | None = None, *, echo: bool = False):
        self.server_path = Path(server_path) if server_path else SERVER_PATH
        self.echo = echo
        self.proc: subprocess.Popen[str] | None = None
        self._next_id = 1
        self.server_info: dict[str, Any] | None = None
        self.capabilities: dict[str, Any] | None = None

    def __enter__(self) -> "StdioMcpClient":
        self.start()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def start(self) -> None:
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        env["PYTHONUTF8"] = "1"
        self.proc = subprocess.Popen(
            [sys.executable, str(self.server_path)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            bufsize=1,
            env=env,
        )

    def close(self) -> None:
        if self.proc is None:
            return
        if self.proc.stdin:
            try:
                self.proc.stdin.close()
            except Exception:
                pass
        try:
            self.proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        self.proc = None

    def initialize(self) -> dict[str, Any]:
        result = self.request(
            "initialize",
            {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": {
                    "name": "mcp-tutorial-client",
                    "version": "0.1.0",
                },
            },
        )
        self.server_info = result.get("serverInfo")
        self.capabilities = result.get("capabilities")
        self.notify("notifications/initialized")
        return result

    def request(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        msg_id = self._next_id
        self._next_id += 1
        self._write(request(msg_id, method, params))
        while True:
            message = self._read()
            if message.get("id") != msg_id:
                continue
            if "error" in message:
                raise McpError(message)
            result = message.get("result")
            if not isinstance(result, dict):
                raise RuntimeError(f"响应缺少 result 对象: {message}")
            return result

    def notify(self, method: str, params: dict[str, Any] | None = None) -> None:
        self._write(notification(method, params))

    def _write(self, message: dict[str, Any]) -> None:
        if self.proc is None or self.proc.stdin is None:
            raise RuntimeError("客户端尚未启动")
        line = dumps(message)
        if self.echo:
            print("→", line)
        self.proc.stdin.write(line + "\n")
        self.proc.stdin.flush()

    def _read(self) -> dict[str, Any]:
        if self.proc is None or self.proc.stdout is None:
            raise RuntimeError("客户端尚未启动")
        line = self.proc.stdout.readline()
        if not line:
            stderr = ""
            if self.proc.stderr is not None:
                stderr = self.proc.stderr.read()
            raise RuntimeError(f"服务器已退出。stderr:\n{stderr}")
        if self.echo:
            print("←", line.rstrip("\n"))
        return loads(line)
