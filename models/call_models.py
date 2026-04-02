from pydantic import BaseModel, Field
from typing import Optional


# ------------------------------------------------------------------ #
# Outbound Call
# ------------------------------------------------------------------ #

class InitiateCallRequest(BaseModel):
    """Request body to start an outbound Teams call."""
    target_user_id: str = Field(..., description="Azure AD Object ID of the target Teams user")
    tenant_id: str = Field(..., description="Azure AD Tenant ID of the target user")
    display_name: str = Field(default="Bot Call", description="Display name shown to the callee")
    callback_url: Optional[str] = Field(
        default=None,
        description="Override the callback URL for this call (optional)"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "target_user_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
                "tenant_id": "yyyyyyyy-yyyy-yyyy-yyyy-yyyyyyyyyyyy",
                "display_name": "Teams Bot",
            }
        }
    }


class InitiateCallResponse(BaseModel):
    call_id: str
    state: str
    direction: str


# ------------------------------------------------------------------ #
# Transfer Call
# ------------------------------------------------------------------ #

class TransferCallRequest(BaseModel):
    transfer_to_user_id: str = Field(..., description="Azure AD Object ID to transfer the call to")
    tenant_id: str = Field(..., description="Tenant ID of the transfer target")


# ------------------------------------------------------------------ #
# Play Prompt
# ------------------------------------------------------------------ #

class PlayPromptRequest(BaseModel):
    audio_uri: str = Field(
        ...,
        description="Publicly accessible URL to a .wav audio file"
    )
    client_context: str = Field(
        default="play-prompt",
        description="Unique context string for tracking this prompt"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "audio_uri": "https://your-public-url.ngrok.io/audio/greeting.wav",
                "client_context": "welcome-message",
            }
        }
    }


# ------------------------------------------------------------------ #
# Record Response
# ------------------------------------------------------------------ #

class RecordResponseRequest(BaseModel):
    max_seconds: int = Field(
        default=10,
        ge=1,
        le=120,
        description="Maximum recording duration in seconds"
    )


# ------------------------------------------------------------------ #
# Mute Participant
# ------------------------------------------------------------------ #

class MuteParticipantRequest(BaseModel):
    participant_id: str = Field(..., description="ID of the participant to mute")


# ------------------------------------------------------------------ #
# Graph Callback (incoming notifications from Microsoft Graph)
# ------------------------------------------------------------------ #

class CallbackNotification(BaseModel):
    """
    Microsoft Graph sends call state change notifications to the callbackUri.
    This model captures the raw notification payload.
    """
    value: Optional[list] = None

    model_config = {"extra": "allow"}
