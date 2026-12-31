import asyncio
import random

import httpx
from fastapi import FastAPI, Request, Response
from pydantic import BaseModel

from chaospulse.config import ChaosConfig

class ChaosState(BaseModel):
    latency_ms: int = 500
    error_rate: float = 0.2
    error_status: int = 500

class ChaosUpdate(BaseModel):
    latency_ms: int | None = None
    error_rate: float | None = None
    error_status: int | None = None

def create_app(config: ChaosConfig) -> FastAPI:
    app = FastAPI(title="ChaosPulse")
    state = ChaosState(
        latency_ms=config.fault.latency_ms,
        error_rate=config.fault.error_rate,
        error_status=config.fault.error_status,
    )

    @app.get("/__chaos")
    async def get_chaos():
        return state

    @app.post("/__chaos")
    async def update_chaos(update: ChaosUpdate):
        if update.latency_ms is not None:
            state.latency_ms = update.latency_ms
        if update.error_rate is not None:
            state.error_rate = update.error_rate
        if update.error_status is not None:
            state.error_status = update.error_status
        return {"ok": True, "chaos": state}

    @app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"])
    async def proxy(path: str, request: Request):
        # 1. Latencia
        if state.latency_ms > 0:
            await asyncio.sleep(state.latency_ms / 1000)

        # 2. Errores aleatorios
        if state.error_rate > 0 and random.random() < state.error_rate:
            return Response(
                content=f'{{"error": "chaos injected", "status": {state.error_status}}}',
                status_code=state.error_status,
                media_type="application/json",
            )

        # 3. Forward al target real
        url = f"{config.target_url.rstrip('/')}/{path}"
        async with httpx.AsyncClient() as client:
            resp = await client.request(
                method=request.method,
                url=url,
                params=dict(request.query_params),
                headers={k: v for k, v in request.headers.items() if k.lower() != "host"},
                content=await request.body(),
            )
        return Response(
            content=resp.content,
            status_code=resp.status_code,
            headers={k: v for k, v in resp.headers.items() if k.lower() not in ("content-length", "transfer-encoding", "connection")},
            media_type=resp.headers.get("content-type"),
        )

    return app