"""Per-request Code Ocean client resolution for the streamable-HTTP transport."""

from functools import lru_cache

from codeocean import CodeOcean
from mcp.server.fastmcp import FastMCP
from starlette.requests import Request


@lru_cache(maxsize=32)
def _cached_client(
    domain: str, token: str, agent_id: str | None, agent_session_id: str | None = None, space_id: str | None = None
) -> CodeOcean:
    """Return a client for the given credentials, session and space, reusing its connection pool across requests."""
    return CodeOcean(
        domain=domain, token=token, agent_id=agent_id, agent_session_id=agent_session_id, space_id=space_id
    )


def _bearer_token(request: Request) -> str | None:
    """Return the token from an 'Authorization: Bearer <token>' header, or None for any other scheme."""
    scheme, _, token = request.headers.get("authorization", "").partition(" ")
    if scheme.lower() != "bearer":
        return None
    return token.strip() or None


def _agent_session_id(request: Request) -> str | None:
    """Return the 'Agent-Session-Id' header, which the SDK forwards so Code Ocean tags what the session creates."""
    return request.headers.get("agent-session-id", "").strip() or None


def _space_id(request: Request) -> str | None:
    """Return the 'Space-ID' header, which the SDK forwards so Code Ocean acts in that space rather than Overview."""
    return request.headers.get("space-id", "").strip() or None


class RequestScopedClient:
    """A `CodeOcean` stand-in that resolves to the calling request's own client on every attribute access.

    Tools reach the SDK as `client.<sub_client>.<method>(...)`, evaluated when the tool runs, so wrapping
    the client is enough to give each request its own credentials without touching the tools themselves.

    Outside a request — tool registration, where descriptions are read from SDK docstrings — attribute
    access resolves to a client built from the environment's token, which issues no network call.
    """

    def __init__(self, mcp: FastMCP, domain: str, token: str | None, agent_id: str | None):
        """Wrap the credentials that are fixed for the process, around the token that varies per request."""
        self._mcp = mcp
        self._domain = domain
        self._token = token
        self._agent_id = agent_id

    def __getattr__(self, name: str):
        """Delegate to the calling request's client."""
        return getattr(self._resolve(), name)

    def _resolve(self) -> CodeOcean:
        try:
            request = self._mcp.get_context().request_context.request
        except ValueError:
            # Registration happens outside any request, so it needs no credential of its own.
            return _cached_client(self._domain, self._token or "", self._agent_id)
        token = _bearer_token(request) if request is not None else None
        if not token:
            raise ValueError("Missing Code Ocean API token: send it as an 'Authorization: Bearer <token>' header.")
        return _cached_client(self._domain, token, self._agent_id, _agent_session_id(request), _space_id(request))
