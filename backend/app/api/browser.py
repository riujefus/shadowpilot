import base64
import os
import tempfile
from typing import Any, Dict, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.browser_manager import browser_manager
from app.services.worker_pool import worker_pool
from app.websocket.activity_handler import activity_handler

router = APIRouter(prefix="/browser", tags=["browser"])


class BrowserNavigateRequest(BaseModel):
    worker_id: str
    url: str


class BrowserScreenshotRequest(BaseModel):
    worker_id: str


async def _assert_worker_exists(worker_id: str):
    if not await worker_pool.has_worker(worker_id):
        raise HTTPException(
            status_code=400,
            detail=f"Worker '{worker_id}' not found. Create/select worker first."
        )


@router.post("/navigate")
async def navigate_browser(request: BrowserNavigateRequest) -> Dict[str, Any]:
    """Navigate an embedded Playwright-controlled browser worker."""
    await _assert_worker_exists(request.worker_id)
    success = await browser_manager.navigate(request.worker_id, request.url)
    await activity_handler.broadcast({
        "type": "browser.navigation",
        "worker_id": request.worker_id,
        "url": request.url,
        "result": "success" if success else "failed",
    })

    if not success:
        detail = browser_manager.get_last_navigation_error() or "Navigation failed"
        raise HTTPException(status_code=500, detail=detail)

    return {"ok": True, "worker_id": request.worker_id, "url": request.url}


@router.post("/screenshot-live")
async def screenshot_live(request: BrowserScreenshotRequest) -> Dict[str, Any]:
    """Return a base64 screenshot for rendering inside the desktop UI."""
    await _assert_worker_exists(request.worker_id)
    fd, path = tempfile.mkstemp(prefix=f"{request.worker_id}_", suffix=".png")
    os.close(fd)

    try:
        success = await browser_manager.screenshot(request.worker_id, path)
        if not success:
            raise HTTPException(status_code=500, detail="Screenshot failed")

        with open(path, "rb") as image_file:
            encoded = base64.b64encode(image_file.read()).decode("ascii")

        return {
            "worker_id": request.worker_id,
            "mime_type": "image/png",
            "data_url": f"data:image/png;base64,{encoded}",
        }
    finally:
        if os.path.exists(path):
            os.remove(path)


@router.get("/dom/{worker_id}")
async def dom_snapshot(worker_id: str) -> Dict[str, Optional[Any]]:
    """Return DOM metadata for AI analysis and inspection overlays."""
    await _assert_worker_exists(worker_id)
    snapshot = await browser_manager.evaluate(
        worker_id,
        """() => ({
          title: document.title,
          url: location.href,
          text: document.body?.innerText?.slice(0, 12000) || "",
          links: Array.from(document.querySelectorAll("a")).slice(0, 80).map((node) => ({
            text: node.innerText,
            href: node.href
          })),
          buttons: Array.from(document.querySelectorAll("button,[role='button']")).slice(0, 80).map((node) => ({
            text: node.innerText || node.getAttribute("aria-label") || "",
            selector: node.id ? `#${node.id}` : node.tagName.toLowerCase()
          }))
        })""",
    )

    return {"worker_id": worker_id, "snapshot": snapshot}
