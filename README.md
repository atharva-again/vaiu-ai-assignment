# VAIU Voice Agent — Phone Number Collection

A voice agent that collects 10-digit Indian mobile phone numbers through natural conversation, handling English, Hindi, and Hinglish input.

## Tech Stack

| Component | Choice |
|---|---|
| Framework | LiveKit Agents (Python) |
| STT | Sarvam (`saaras:v3`, codemix) |
| TTS | ElevenLabs |
| LLM | Groq (Llama 3.1) |
| VAD | Silero |
| Backend | FastAPI |
| Database | SQLite |
| Package Manager | uv |

## Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) package manager
- [LiveKit server](https://docs.livekit.io/home/self-hosting/local-development/) running locally
- API keys (see Environment Variables)

## Setup

```bash
# Install dependencies
uv sync

# Copy env template and fill in your keys
cp .env.example .env
```

## Environment Variables

| Variable | Description | Where to get |
|---|---|---|
| `LIVEKIT_URL` | LiveKit server WebSocket URL | Your LiveKit instance |
| `LIVEKIT_API_KEY` | LiveKit API key | LiveKit Cloud dashboard or local config |
| `LIVEKIT_API_SECRET` | LiveKit API secret | LiveKit Cloud dashboard or local config |
| `SARVAM_API_KEY` | Sarvam STT API key | [dashboard.sarvam.ai](https://dashboard.sarvam.ai) |
| `SARVAM_MODEL` | Sarvam STT model | Default: `saaras:v3` |
| `SARVAM_LANGUAGE` | Sarvam language code (`unknown` auto-detect) | Default: `unknown` |
| `SARVAM_MODE` | Sarvam STT mode (`codemix` for Hinglish) | Default: `codemix` |
| `SARVAM_FLUSH_SIGNAL` | Sarvam streaming flush signal toggle | Default: `true` |
| `ELEVENLABS_API_KEY` | ElevenLabs API key | [elevenlabs.io](https://elevenlabs.io) |
| `ELEVEN_VOICE_ID` | ElevenLabs voice id | Default: `mCQMfsqGDT6IDkEKR20a` |

Sarvam bulbul:v3 supports `bn-IN, en-IN, gu-IN, hi-IN, kn-IN, ml-IN, mr-IN, od-IN, pa-IN, ta-IN, te-IN`.
Set `SARVAM_TTS_LANGUAGE` to match your deployment language preference.
| `GROQ_API_KEY` | Groq LLM API key | [console.groq.com](https://console.groq.com/keys) (free) |
| `BACKEND_URL` | Backend API base URL | Default: `http://localhost:8000` |

## Running

### 1. Start the Backend API

```bash
uv run uvicorn src.api.app:app --host 0.0.0.0 --port 8000 --reload
```

### 2. Start the Voice Agent

```bash
uv run python -m src.agent.main dev
```

### 3. Test with LiveKit

Use the LiveKit CLI or web tester to connect to your agent and speak a phone number.

## API Endpoints

### POST /api/phone
Save a validated phone number.

```bash
curl -X POST http://localhost:8000/api/phone \
  -H "Content-Type: application/json" \
  -d '{"raw_transcript": "nine eight seven six five four three two one zero", "parsed_number": "9876543210", "language": "en"}'
```

### GET /api/phone
List all collected phone numbers.

```bash
curl http://localhost:8000/api/phone
```

### DELETE /api/phone/:id
Delete a phone number entry.

```bash
curl -X DELETE http://localhost:8000/api/phone/1
```

## Project Structure

```
├── src/
│   ├── agent/
│   │   ├── main.py          # LiveKit AgentServer entrypoint
│   │   ├── agent.py         # PhoneCollectionAgent class
│   │   └── prompts.py       # Conversation strings
│   ├── parser/
│   │   ├── parse_phone.py   # parsePhoneNumber() — deterministic parser
│   │   └── digit_maps.py    # Hindi/English digit word mappings
│   ├── api/
│   │   ├── app.py           # FastAPI application
│   │   ├── routes.py        # POST/GET/DELETE /api/phone
│   │   └── models.py        # Pydantic request/response models
│   └── db/
│       ├── connection.py    # SQLite connection
│       └── repository.py    # CRUD operations
├── tests/
│   └── test_parse_phone.py  # Unit tests for parsePhoneNumber()
├── pyproject.toml
└── .env.example
```

## parsePhoneNumber()

The deterministic phone number parser handles:

- **English digits**: "nine eight seven" → "987"
- **Hindi words (Devanagari)**: "नौ आठ सात" → "987"
- **Hinglish (romanized)**: "nau aath saat" → "987"
- **Mixed input**: "nine aath saat 6 5" → "98765"
- **Special patterns**: "double seven" → "77", "triple nine" → "999", "oh" → "0"
- **Validation**: Exactly 10 digits, starting with 6-9 (Indian mobile format)

## Running Tests

```bash
uv run pytest tests/ -v
```

## Type Checking

```bash
uv run ty check
```
