"""End-to-end tests for the streamable-HTTP transport and its per-request credentials.

A stub Code Ocean API echoes back the token, agent session and space it was called with, so each assertion
follows them from the MCP request headers all the way to the outgoing API call.
"""

import asyncio
import base64
import json
import os
import socket
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import httpx
import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.streamable_http import streamable_http_client
from mcp_client import get_tools

SERVER_SCRIPT_PATH = str(Path(__file__).parent.parent / "src" / "codeocean_mcp_server" / "server.py")

# Upper bound on the test's own waits, so a regression fails the test instead of hanging it.
RENDEZVOUS_TIMEOUT = 5.0

# The stub API's escape hatch from a release that never comes, far enough past the test's own waits
# that it cannot be what frees the server first.
HELD_REQUEST_TIMEOUT = 60.0


class _EchoTokenHandler(BaseHTTPRequestHandler):
    """Answer the custom metadata endpoint with the basic-auth user, which is the API token.

    An 'Agent-Session-Id' header, then a 'Space-ID' header, are echoed as further categories when the call
    carries them.

    A token named "slow-..." stands in for a tool that waits on Code Ocean: the handler reports that
    the request has arrived, then holds the response until the test releases it. Only a released
    request is answered, so the test cannot mistake a lapsed hold for a server that stayed free.
    """

    slow_started = threading.Event()
    slow_released = threading.Event()

    def do_GET(self):  # noqa: D102, N802
        user = base64.b64decode(self.headers["Authorization"].split(" ")[1]).decode().split(":")[0]
        if user.startswith("slow-"):
            self.slow_started.set()
            if not self.slow_released.wait(HELD_REQUEST_TIMEOUT):
                self.send_error(500, "the held request was never released")
                return
        categories = [user]
        if agent_session_id := self.headers.get("Agent-Session-Id"):
            categories.append(agent_session_id)
        if space_id := self.headers.get("Space-ID"):
            categories.append(space_id)
        body = json.dumps({"categories": categories}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # noqa: D102
        pass


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _wait_until_listening(port: int, timeout: float = 30.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        with socket.socket() as sock:
            if sock.connect_ex(("127.0.0.1", port)) == 0:
                return
        time.sleep(0.1)
    raise TimeoutError(f"MCP server did not start listening on port {port}")


@pytest.fixture(scope="module")
def http_server():
    """Serve the MCP server over streamable-HTTP against a stub Code Ocean API, and yield URL and domain."""
    api = ThreadingHTTPServer(("127.0.0.1", 0), _EchoTokenHandler)
    threading.Thread(target=api.serve_forever, daemon=True).start()

    port = _free_port()
    env = {**os.environ, "CODEOCEAN_DOMAIN": f"http://127.0.0.1:{api.server_address[1]}"}
    env.pop("CODEOCEAN_TOKEN", None)
    process = subprocess.Popen(
        [sys.executable, SERVER_SCRIPT_PATH, "--transport", "streamable-http", "--port", str(port)],
        env=env,
    )
    try:
        _wait_until_listening(port)
        yield f"http://127.0.0.1:{port}/mcp", env["CODEOCEAN_DOMAIN"]
    finally:
        process.terminate()
        process.wait(timeout=30)
        api.shutdown()


def _stdio_server(domain: str) -> StdioServerParameters:
    """Describe the same server run over stdio, against the same Code Ocean domain."""
    return StdioServerParameters(
        command=sys.executable,
        args=[SERVER_SCRIPT_PATH],
        env={"CODEOCEAN_DOMAIN": domain, "CODEOCEAN_TOKEN": "token"},
    )


async def _call_get_custom_metadata(
    url: str,
    token: str | None,
    scheme: str = "Bearer",
    agent_session_id: str | None = None,
    space_id: str | None = None,
):
    headers = {"Authorization": f"{scheme} {token}"} if token else {}
    if agent_session_id:
        headers["Agent-Session-Id"] = agent_session_id
    if space_id:
        headers["Space-ID"] = space_id
    async with httpx.AsyncClient(headers=headers) as http_client:
        async with streamable_http_client(url, http_client=http_client) as (read_stream, write_stream, _):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                return await session.call_tool("get_custom_metadata", {})


def test_concurrent_requests_use_their_own_token(http_server):
    """Each request acts with the token from its own authorization header."""
    url, _ = http_server

    async def both():
        return await asyncio.gather(
            _call_get_custom_metadata(url, "alice-token"),
            _call_get_custom_metadata(url, "bob-token"),
        )

    alice, bob = asyncio.run(both())
    assert alice.structuredContent["categories"] == ["alice-token"]
    assert bob.structuredContent["categories"] == ["bob-token"]


def test_a_slow_tool_does_not_hold_up_other_requests(http_server):
    """A second session is served while a tool call is still waiting on Code Ocean.

    Fails if the synchronous tool runs on the event loop: the fast request then cannot even
    initialize until the slow one is released, and times out.
    """
    url, _ = http_server
    handler = _EchoTokenHandler

    async def fast_while_slow_is_blocked():
        slow = asyncio.create_task(_call_get_custom_metadata(url, "slow-token"))
        try:
            assert await asyncio.to_thread(handler.slow_started.wait, RENDEZVOUS_TIMEOUT), (
                "the slow tool call never reached the stub API"
            )
            try:
                fast = await asyncio.wait_for(_call_get_custom_metadata(url, "fast-token"), RENDEZVOUS_TIMEOUT)
            except asyncio.TimeoutError:
                pytest.fail("the fast request did not complete while the slow tool call was blocked")
        finally:
            handler.slow_released.set()
        return await slow, fast

    slow, fast = asyncio.run(fast_while_slow_is_blocked())
    assert slow.structuredContent["categories"] == ["slow-token"]
    assert fast.structuredContent["categories"] == ["fast-token"]


def test_agent_session_id_is_forwarded_per_request(http_server):
    """Each request forwards its own Agent-Session-Id header, and a request without one forwards none."""
    url, _ = http_server

    async def three():
        return await asyncio.gather(
            _call_get_custom_metadata(url, "alice-token", agent_session_id="session-1"),
            _call_get_custom_metadata(url, "alice-token", agent_session_id="session-2"),
            _call_get_custom_metadata(url, "alice-token"),
        )

    first, second, none = asyncio.run(three())
    assert first.structuredContent["categories"] == ["alice-token", "session-1"]
    assert second.structuredContent["categories"] == ["alice-token", "session-2"]
    assert none.structuredContent["categories"] == ["alice-token"]


def test_space_id_is_forwarded_per_request(http_server):
    """Each request forwards its own Space-ID header, and a request without one forwards none."""
    url, _ = http_server

    async def three():
        return await asyncio.gather(
            _call_get_custom_metadata(url, "alice-token", space_id="space-1"),
            _call_get_custom_metadata(url, "alice-token", space_id="space-2"),
            _call_get_custom_metadata(url, "alice-token"),
        )

    first, second, none = asyncio.run(three())
    assert first.structuredContent["categories"] == ["alice-token", "space-1"]
    assert second.structuredContent["categories"] == ["alice-token", "space-2"]
    assert none.structuredContent["categories"] == ["alice-token"]


def test_request_without_credential_is_refused(http_server):
    """A request carrying no token is refused rather than served with the environment's client."""
    url, _ = http_server
    result = asyncio.run(_call_get_custom_metadata(url, None))
    assert result.isError
    assert "Missing Code Ocean API token" in result.content[0].text


def test_non_bearer_credential_is_refused(http_server):
    """A token offered under any scheme other than Bearer is refused rather than used."""
    url, _ = http_server
    result = asyncio.run(_call_get_custom_metadata(url, "alice-token", scheme="Basic"))
    assert result.isError
    assert "Missing Code Ocean API token" in result.content[0].text


def test_tool_definitions_match_stdio(http_server):
    """Serving over HTTP leaves tool names, schemas and descriptions exactly as stdio serves them."""
    url, domain = http_server

    async def list_over_http():
        async with streamable_http_client(url) as (read_stream, write_stream, _):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                return (await session.list_tools()).tools

    over_stdio = get_tools(_stdio_server(domain))
    assert [t.model_dump() for t in asyncio.run(list_over_http())] == [t.model_dump() for t in over_stdio]
