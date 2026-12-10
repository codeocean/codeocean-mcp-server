"""Unit tests for the get_*_permissions tools."""

import asyncio
from unittest.mock import MagicMock

import pytest
from codeocean import CodeOcean
from mcp.server.fastmcp import FastMCP

from codeocean_mcp_server.tools import capsules, data_assets

PERMISSIONS_RESPONSE = {
    "users": [{"email": "owner@example.com", "role": "owner"}],
    "groups": [{"group": "research", "role": "viewer"}],
    "everyone": "none",
    "share_assets": False,
}


@pytest.fixture
def mcp_server():
    """Return a FastMCP server with the capsule and data asset tools on a client whose GET returns permissions."""
    client = CodeOcean(domain="https://codeocean.example.com", token="token")
    response = MagicMock()
    response.json.return_value = PERMISSIONS_RESPONSE
    client.session.get = MagicMock(return_value=response)
    server = FastMCP("test")
    capsules.add_tools(server, client)
    data_assets.add_tools(server, client)
    return server


@pytest.mark.parametrize(
    ("tool", "arguments"),
    [
        ("get_capsule_permissions", {"capsule_id": "capsule-id"}),
        ("get_data_asset_permissions", {"data_asset_id": "data-asset-id"}),
    ],
)
def test_permissions_tool_returns_users_and_groups(mcp_server, tool, arguments):
    """The tool's return annotation must accept the Permissions object the SDK client returns."""
    _, structured = asyncio.run(mcp_server.call_tool(tool, arguments))
    assert structured == PERMISSIONS_RESPONSE
