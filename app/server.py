from __future__ import annotations

import os
import threading
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.engine import Simulation
from app.llm import LLMConfig, LLMNotConfiguredError, LLMRequestError, chat as llm_chat

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "data" / "paper_desk.db"
WEB_DIR = ROOT / "web"


class OrderBody(BaseModel):
    symbol: str = Field(min_length=1, max_length=10)
    side: str = Field(min_length=1, max_length=8)
    qty: int = Field(gt=0)


class BotBody(BaseModel):
    enabled: bool
    symbol: str = Field(default="HPG", min_length=1, max_length=10)


class LLMChatBody(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    system: Optional[str] = Field(default=None, max_length=4000)


def create_app(db_path: Optional[str] = None, seed: int = 42) -> FastAPI:
    path = db_path or os.environ.get("PAPER_DESK_DB") or str(DEFAULT_DB)
    sim = Simulation(path, seed=seed)
    lock = threading.RLock()

    app = FastAPI(
        title="VND Paper Desk",
        version="0.1.0",
        description="Local paper-trading simulator. No real orders, no broker connection.",
    )
    app.state.sim = sim
    app.state.lock = lock

    @app.exception_handler(Exception)
    async def unhandled(_: Request, exc: Exception):
        return JSONResponse(status_code=500, content={"ok": False, "reason": str(exc)})

    @app.get("/api/health")
    def health() -> dict:
        return {"ok": True, "mode": "paper", "data": "synthetic"}

    @app.get("/api/config")
    def config() -> dict:
        # Never expose secrets. Only status for handoff.
        return {
            "ok": True,
            "mode": "paper",
            "data_provider": "synthetic",
            "llm": LLMConfig.from_env().public_status(),
        }

    @app.get("/api/state")
    def state(symbol: str = "HPG") -> dict:
        with lock:
            return sim.state(symbol)

    @app.post("/api/order")
    def order(body: OrderBody) -> dict:
        with lock:
            result = sim.order(body.symbol, body.side, body.qty)
            return {**result, "state": sim.state(body.symbol)}

    @app.post("/api/advance")
    def advance() -> dict:
        with lock:
            return sim.advance()

    @app.post("/api/reset")
    def reset() -> dict:
        with lock:
            return {"ok": True, "state": sim.reset()}

    @app.post("/api/bot")
    def bot(body: BotBody) -> dict:
        with lock:
            try:
                return {"ok": True, **sim.set_bot(body.enabled, body.symbol)}
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/llm/chat")
    def llm_chat_route(body: LLMChatBody) -> dict:
        # Product handoff endpoint: user plugs their own OpenAI-compatible LLM API.
        # No broker/order execution. No key logging.
        try:
            return llm_chat(body.message, system=body.system)
        except LLMNotConfiguredError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except LLMRequestError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    if WEB_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")

        @app.get("/", include_in_schema=False)
        def index() -> FileResponse:
            return FileResponse(WEB_DIR / "index.html")

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host=os.environ.get("PAPER_DESK_HOST", "127.0.0.1"),
        port=int(os.environ.get("PAPER_DESK_PORT", "8000")),
        reload=False,
    )
