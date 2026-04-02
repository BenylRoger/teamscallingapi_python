# Teams Call API — Python / FastAPI

A Python + FastAPI port of the [teamscallingapi](https://github.com/BenylRoger/teamscallingapi) .NET project.  
Uses the **Microsoft Graph Communications API** to initiate, manage, and control Microsoft Teams calls.

---

## Project Structure

```
teams_call_api/
├── main.py                  # FastAPI app entry point
├── config.py                # Settings loaded from .env
├── services/
│   └── graph_service.py     # All Microsoft Graph API calls
├── models/
│   └── call_models.py       # Pydantic request/response models
├── routers/
│   └── call_router.py       # All API endpoints
├── static/
│   └── audio/               # .wav files served publicly
├── requirements.txt
├── .env.example             # Copy to .env and fill in values
└── README.md
```

---

## Prerequisites

### 1. Python
Python 3.11+ recommended.

### 2. Azure AD App Registration
Go to [portal.azure.com](https://portal.azure.com) → Azure Active Directory → App Registrations → New Registration.

After creating the app, add these **Application permissions** (not Delegated) under API Permissions → Microsoft Graph:

| Permission | Purpose |
|---|---|
| `Calls.Initiate.All` | Start outbound 1:1 calls |
| `Calls.InitiateGroupCall.All` | Start group calls |
| `Calls.JoinGroupCall.All` | Join existing calls |
| `Calls.AccessMedia.All` | Play prompts, record audio |

Click **Grant admin consent** after adding permissions.

Create a **Client Secret** under Certificates & Secrets and note it down.

### 3. ngrok (for local development)
Microsoft Graph needs to POST call state notifications to your `callbackUri`.  
For local dev, use [ngrok](https://ngrok.com) to expose your local server:

```bash
ngrok http 8000
# Copy the https://xxxxx.ngrok.io URL into your .env as CALLBACK_BASE_URL
```

---

## Setup

```bash
# 1. Clone / unzip the project
cd teams_call_api

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure credentials
cp .env.example .env
# Edit .env and fill in your Azure values

# 5. Run the server
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

---

## API Endpoints

Once running, visit **http://localhost:8000/docs** for the interactive Swagger UI.

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/calls/` | Initiate an outbound Teams call |
| `POST` | `/api/calls/callback` | Graph notification callback (auto-called by Microsoft) |
| `GET` | `/api/calls/{call_id}` | Get current call state |
| `DELETE` | `/api/calls/{call_id}` | Hang up / end a call |
| `POST` | `/api/calls/{call_id}/transfer` | Transfer call to another user |
| `POST` | `/api/calls/{call_id}/play-prompt` | Play audio during a call |
| `POST` | `/api/calls/{call_id}/record` | Record caller voice response |
| `GET` | `/api/calls/{call_id}/participants` | List call participants |
| `POST` | `/api/calls/{call_id}/participants/mute` | Mute a participant |
| `GET` | `/health` | Health check |

---

## Example: Initiate a Call

```bash
curl -X POST http://localhost:8000/api/calls/ \
  -H "Content-Type: application/json" \
  -d '{
    "target_user_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
    "tenant_id": "yyyyyyyy-yyyy-yyyy-yyyy-yyyyyyyyyyyy",
    "display_name": "Teams Bot"
  }'
```

---

## Audio Files

Place `.wav` files in `static/audio/`. They are served at:

```
https://your-public-url/audio/<filename>.wav
```

Use this URL as `audio_uri` in the `/play-prompt` endpoint.

**Requirements for Graph audio:**
- Format: WAV (PCM)
- Sample rate: 16 kHz
- Channels: Mono
- Bit depth: 16-bit

---

## .NET → Python Mapping

| .NET (original) | Python/FastAPI |
|---|---|
| `Program.cs` | `main.py` |
| `appsettings.json` | `.env` + `config.py` |
| `Services/GraphService.cs` | `services/graph_service.py` |
| `Controllers/CallController.cs` | `routers/call_router.py` |
| `Models/` | `models/call_models.py` |
| `wwwroot/audio/` | `static/audio/` |
| `HttpClient` | `httpx.AsyncClient` |
| `IConfiguration` | `pydantic-settings` |
| `builder.Services.AddSingleton<T>()` | `Depends(get_graph_service)` |
| `app.UseStaticFiles()` | `StaticFiles(directory=...)` |
| Swagger (built-in .NET) | `/docs` (built-in FastAPI) |

---

## Notes

- The `callbackUri` **must be HTTPS and publicly reachable** by Microsoft's servers.
- Token caching is built into `GraphService` — tokens are reused until 60 s before expiry.
- For production, consider securing the `/api/calls/callback` endpoint with a validation token.
