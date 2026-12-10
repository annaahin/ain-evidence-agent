"""근거 검증 응대 MCP 서버 (Streamable HTTP, 경로 /mcp, 상태 확인 /health).

실행: python -m app.server   (PORT 기본 8000)
"""

from __future__ import annotations

import os
from typing import Annotated

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from pydantic import Field
from starlette.requests import Request
from starlette.responses import JSONResponse

from .service_review import verify

mcp = FastMCP(
    "evidence-call-mcp",
    host="0.0.0.0",
    port=int(os.environ.get("PORT", "8000")),
    streamable_http_path="/mcp",
    stateless_http=True,
    json_response=True,
    transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
)

@mcp.tool()
def verify_service_claim(service: str, field: str, value: str, quote: str) -> dict:
    """업무별 등록 문서와 수량(count) 또는 규격(size, mm)을 대조한 판정과 근거."""
    return verify(service, field, value, quote)


@mcp.custom_route("/health", methods=["GET", "HEAD"])
async def health(_: Request) -> JSONResponse:
    return JSONResponse({"status": "ok"})


app = mcp.streamable_http_app()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
