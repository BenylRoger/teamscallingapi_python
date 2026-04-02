import uuid
import time
import logging
import httpx
from config import settings

logger = logging.getLogger(__name__)

GRAPH_BASE = "https://graph.microsoft.com/v1.0"


class GraphService:

    def __init__(self):
        self._token: str | None = None
        self._token_expiry: float = 0.0

    # ── Auth ──────────────────────────────────────────────────────────────────

    async def _get_token(self) -> str:
        if self._token and time.time() < self._token_expiry - 60:
            return self._token

        logger.info("[GraphService] Acquiring access token...")
        url = f"https://login.microsoftonline.com/{settings.AZURE_TENANT_ID}/oauth2/v2.0/token"

        async with httpx.AsyncClient() as client:
            resp = await client.post(url, data={
                "grant_type":    "client_credentials",
                "client_id":     settings.AZURE_CLIENT_ID,
                "client_secret": settings.AZURE_CLIENT_SECRET,
                "scope":         "https://graph.microsoft.com/.default",
            })
            resp.raise_for_status()
            data = resp.json()

        self._token = data["access_token"]
        self._token_expiry = time.time() + data.get("expires_in", 3600)
        logger.info("[GraphService] Token acquired.")
        return self._token

    def _headers(self, token: str) -> dict:
        return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    # ── Initiate outgoing call ────────────────────────────────────────────────

    async def initiate_call(self, target_user_id: str, callback_url: str, bot_id: str) -> dict:
        logger.info("[GraphService] Initiating call to user %s", target_user_id)
        token = await self._get_token()

        payload = {
            "@odata.type":        "#microsoft.graph.call",
            "direction":          "outgoing",
            "callbackUri":        callback_url,
            "requestedModalities": ["audio"],
            "tenantId":           settings.AZURE_TENANT_ID,
            "mediaConfig": {
                "@odata.type": "#microsoft.graph.serviceHostedMediaConfig"
            },
            "source": {
                "@odata.type": "#microsoft.graph.participantInfo",
                "identity": {
                    "@odata.type": "#microsoft.graph.identitySet",
                    "application": {
                        "@odata.type": "#microsoft.graph.identity",
                        "id":          bot_id,
                        "displayName": "TeamsCallBot"
                    }
                }
            },
            "targets": [
                {
                    "@odata.type": "#microsoft.graph.invitationParticipantInfo",
                    "identity": {
                        "@odata.type": "#microsoft.graph.identitySet",
                        "user": {
                            "@odata.type": "#microsoft.graph.identity",
                            "id": target_user_id
                        }
                    }
                }
            ]
        }

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{GRAPH_BASE}/communications/calls",
                json=payload,
                headers=self._headers(token)
            )
            resp.raise_for_status()
            result = resp.json()

        logger.info("[GraphService] Call created. CallId: %s", result.get("id"))
        return result

    # ── Answer incoming call ──────────────────────────────────────────────────

    async def answer_call(self, call_id: str) -> None:
        logger.info("[GraphService] Answering call %s", call_id)
        token = await self._get_token()

        payload = {
            "callbackUri": settings.CALLBACK_URL,
            "mediaConfig": {"@odata.type": "#microsoft.graph.serviceHostedMediaConfig"},
            "acceptedModalities": ["audio"]
        }

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{GRAPH_BASE}/communications/calls/{call_id}/answer",
                json=payload,
                headers=self._headers(token)
            )
            resp.raise_for_status()

        logger.info("[GraphService] Call %s answered.", call_id)

    # ── Reject incoming call ──────────────────────────────────────────────────

    async def reject_call(self, call_id: str) -> None:
        logger.info("[GraphService] Rejecting call %s", call_id)
        token = await self._get_token()

        payload = {"reason": "busy"}

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{GRAPH_BASE}/communications/calls/{call_id}/reject",
                json=payload,
                headers=self._headers(token)
            )
            resp.raise_for_status()

        logger.info("[GraphService] Call %s rejected.", call_id)

    # ── Hang up ───────────────────────────────────────────────────────────────

    async def hang_up_call(self, call_id: str) -> None:
        logger.info("[GraphService] Hanging up call %s", call_id)
        token = await self._get_token()

        async with httpx.AsyncClient() as client:
            resp = await client.delete(
                f"{GRAPH_BASE}/communications/calls/{call_id}",
                headers=self._headers(token)
            )
            resp.raise_for_status()

        logger.info("[GraphService] Call %s terminated.", call_id)

    # ── Play audio prompt ─────────────────────────────────────────────────────

    async def play_prompt(self, call_id: str, audio_url: str) -> None:
        logger.info("[GraphService] Playing audio on call %s", call_id)
        token = await self._get_token()

        payload = {
            "clientContext": str(uuid.uuid4()),
            "prompts": [
                {
                    "@odata.type": "#microsoft.graph.mediaPrompt",
                    "mediaInfo": {
                        "@odata.type": "#microsoft.graph.mediaInfo",
                        "uri":        audio_url,
                        "resourceId": str(uuid.uuid4())
                    }
                }
            ]
        }

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{GRAPH_BASE}/communications/calls/{call_id}/playPrompt",
                json=payload,
                headers=self._headers(token)
            )
            resp.raise_for_status()

        logger.info("[GraphService] Audio playing on call %s.", call_id)
