import asyncio
import logging
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from config import settings
from services.graph_service import GraphService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/calls", tags=["calls"])

# Single shared instance — same as AddSingleton<GraphService> in .NET
_graph = GraphService()


# ── POST /api/calls/make-call ─────────────────────────────────────────────────
# Exact match of CallController.MakeCall()

@router.post("/make-call")
async def make_call():
    logger.info("[MakeCall] Initiating Teams call to user %s", settings.TARGET_USER_ID)

    try:
        call = await _graph.initiate_call(
            target_user_id=settings.TARGET_USER_ID,
            callback_url=settings.CALLBACK_URL,
            bot_id=settings.BOT_ID,
        )
        return {
            "Status":      "Call initiated successfully",
            "CallId":      call.get("id"),
            "State":       call.get("state"),
        }

    except Exception as e:
        logger.error("[MakeCall] Error: %s", str(e))
        return JSONResponse(status_code=500, content={"Error": str(e)})


# ── POST /api/calls ───────────────────────────────────────────────────────────
# Exact match of CallbackController.HandleCallback()

@router.post("")
async def handle_callback(request: Request):
    raw_body = await request.json()

    logger.info("=== [Graph Callback Raw] ===")
    logger.info("%s", raw_body)
    logger.info("============================")

    try:
        notifications = raw_body.get("value", [])

        for notification in notifications:
            call_id = None
            state = None

            # Extract callId from resource path e.g. "/app/calls/<id>"
            resource = notification.get("resource", "")
            call_id = resource.split("/")[-1] if resource else None

            resource_data = notification.get("resourceData", {})
            state = resource_data.get("state", "").lower()

            logger.info("[Callback] CallId: %s | State: %s", call_id, state)

            if not call_id:
                continue

            if state == "incoming":
                await _handle_incoming(call_id)

            elif state == "establishing":
                logger.info("[Callback] Call %s establishing...", call_id)

            elif state == "established":
                media_state = resource_data.get("mediaState", {})
                if media_state.get("audio") == "active":
                    logger.info("[Callback] Audio active on call %s ✅ — playing prompt", call_id)
                    await _handle_established(call_id)
                else:
                    logger.info("[Callback] Call %s established — waiting for audio active", call_id)

            elif state == "terminated":
                logger.info("[Callback] Call %s terminated ❌", call_id)

            else:
                logger.info("[Callback] Unknown state: %s", state)

    except Exception as e:
        logger.error("[Callback] Failed to parse payload: %s", str(e))

    # Always return 200 OK — same as return Ok() in .NET
    return {"status": "ok"}


# ── Internal helpers ──────────────────────────────────────────────────────────

async def _handle_incoming(call_id: str):
    behavior = settings.INCOMING_CALL_BEHAVIOR
    logger.info("[Callback] Incoming call — behavior: %s", behavior)

    if behavior == "answer":
        await _graph.answer_call(call_id)
    else:
        await _graph.reject_call(call_id)


async def _handle_established(call_id: str):
    audio_url = settings.AUDIO_PROMPT_URL

    if audio_url:
        try:
            await _graph.play_prompt(call_id, audio_url)
            wait = settings.AUDIO_WAIT_SECONDS
            logger.info("[Callback] Waiting %ss for audio to finish...", wait)
            await asyncio.sleep(wait)
        except Exception as e:
            logger.error("[Callback] Audio play failed: %s", str(e))

    logger.info("[Callback] Ending call %s", call_id)
    await _graph.hang_up_call(call_id)
