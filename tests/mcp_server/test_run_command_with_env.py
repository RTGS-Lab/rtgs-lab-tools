"""Tests for the MCP server's CLI runner."""

import asyncio
import os
import sys

import pytest

pytest.importorskip("mcp.server.fastmcp")

from rtgs_lab_tools.mcp_server import rtgs_lab_tools_mcp_server as server


def run(cmd):
    return asyncio.run(server.run_command_with_env(cmd, dict(os.environ)))


def test_uv_run_uses_server_python():
    stdout, _ = run(["uv", "run", "-c", "import sys; print(sys.executable)"])
    assert stdout.strip() == sys.executable


def test_failure_includes_stderr():
    with pytest.raises(Exception, match="exit code 1: boom"):
        run([sys.executable, "-c", "import sys; sys.exit('boom')"])


def test_timeout_returns_partial_output(monkeypatch):
    monkeypatch.setattr(server, "CLI_TIMEOUT_SECONDS", 2)
    code = "import sys, time; print('partial', file=sys.stderr); time.sleep(30)"
    with pytest.raises(Exception, match=r"timed out after 2 s(.|\n)*partial"):
        run([sys.executable, "-c", code])
