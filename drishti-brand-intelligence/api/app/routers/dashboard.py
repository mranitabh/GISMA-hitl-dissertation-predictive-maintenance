import asyncio
import json
import uuid

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import StreamingResponse

from ..db import tenant_session
from ..security import Principal, current_principal
from ..sim import live_event, snapshot
from .brands import brand_out, load_brand

router = APIRouter(prefix="/v1/brands/{brand_id}", tags=["dashboard"])


def _brand(brand_id: uuid.UUID, p: Principal) -> dict:
    with tenant_session(p.tenant_id) as db:
        return brand_out(load_brand(db, brand_id))


@router.get("/snapshot")
def get_snapshot(brand_id: uuid.UUID, p: Principal = Depends(current_principal)) -> dict:
    return snapshot(_brand(brand_id, p))


@router.get("/live")
async def live(
    brand_id: uuid.UUID,
    request: Request,
    p: Principal = Depends(current_principal),
    interval: float = Query(2.0, ge=0, le=30),
    limit: int = Query(0, ge=0, le=10_000, description="Stop after this many events (0 = until disconnect)"),
) -> StreamingResponse:
    """Server-sent events: orders, leads and competitor moves as they land (simulated in Phase 1)."""
    brand = await asyncio.to_thread(_brand, brand_id, p)
    names = [c["name"] for c in brand["competitors"]]

    async def stream():
        yield "retry: 3000\n\n"
        seq = 0
        while not limit or seq < limit:
            if await request.is_disconnected():
                break
            seq += 1
            yield f"id: {seq}\nevent: activity\ndata: {json.dumps(live_event(brand, seq, names))}\n\n"
            await asyncio.sleep(interval)

    return StreamingResponse(stream(), media_type="text/event-stream",
                             # no-transform stops proxies (incl. the Next.js rewrite) from gzipping and buffering the stream.
                             headers={"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no"})
