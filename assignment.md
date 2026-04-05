# VAIU AI - Internship Assignment

## Voice Agent — Phone Number Collection

**Duration:** 1 day | **Submission:** Public GitHub repository link

---

## Objective

Build a voice agent whose sole purpose is to accurately collect a 10-digit Indian mobile phone number through natural conversation. The agent must handle the many ways a real user speaks a phone number — digit by digit, in groups, with pauses, in Hindi, in English, or in a mix of both.

---

## Framework (Fixed — Pick One)

- **LiveKit Agents** — [docs.livekit.io/agents](https://docs.livekit.io/agents) / [github.com/livekit-examples](https://github.com/livekit-examples)

---

## Core Problem to Solve

Users never speak phone numbers in a single clean stream. Your agent must correctly handle all of the following real-world patterns:

### 1. Grouping Styles

- **Single digits** — `"9… 8… 7… 6… 5… 4… 3… 2… 1… 0"`
- **Double-digit pairs** — `"98, 76, 54, 32, 10"`
- **Triple-digit groups** — `"987, 654, 321, 0"`
- **Large chunks** — `"98765 … 43210"` (first 5 + last 5)
- **Full number at once** — `"9876543210"`

### 2. Pause & Resume

- **User pauses mid-number** — agent must wait silently (up to 4 seconds) and not interrupt, then accumulate remaining digits correctly.
- **User self-corrects** — e.g. *"Nine eight seven — wait, sorry — nine eight six seven…"* — agent detects correction intent and restarts.

### 3. Language Handling

The agent must handle all of the following:

- **English** — `"nine eight seven six five four three two one zero"`
- **Hindi** — `"nau aath saat chhe paanch chaar teen do ek shunya"`
- **Hinglish (mixed)** — `"nine aath saat 6 5 chaar 3 2 1 zero"`
- **Special patterns** — `"double seven"` → `77`, `"triple nine"` → `999`, `"oh"` → `0`, `"shunya / sifar"` → `0`

---

## Technical Requirements

### Speech-to-Text (STT)

- Must support Hindi + English simultaneously.
- **Recommended:** Google Cloud STT (`hi-IN` + `en-IN`), Deepgram with `hi` model, or OpenAI Whisper.
- Enable streaming / interim results so the agent can detect pauses in real time.

### Number Parsing

- Write a dedicated `parsePhoneNumber(transcript)` module that converts raw spoken text to a digit string.
- Must handle all grouping styles, Hindi words, English words, double/triple, and oh/zero/shunya.
- Validate that the output is exactly 10 digits starting with 6–9 (Indian mobile format).

### Pause Detection

- Do not treat a silence gap as end-of-turn while the digit count is below 10.
- Wait up to 4 seconds of silence before prompting the user to continue.

### Text-to-Speech (TTS)

- Use ElevenLabs, Google TTS, or any natural-sounding TTS provider.
- Agent must read back the number **digit by digit** during confirmation — not as one word.

### Backend API (Node.js or Python)

- `POST /api/phone` — save a validated phone number
- `GET /api/phone` — list all collected numbers
- `DELETE /api/phone/:id` — delete an entry

### Database (MongoDB or SQLite)

Store the following fields per record:

| Field | Description |
|---|---|
| `rawTranscript` | What the user actually said |
| `parsedNumber` | The cleaned 10-digit output |
| `language` | `"en"` \| `"hi"` \| `"mixed"` |
| `collectedAt` | Timestamp |

---

## Expected Conversation Flow

```
Agent: "Hello! Please tell me your 10-digit mobile number."
User:  "Nine eight seven six..." [pauses 3 seconds]
Agent: [waits silently — does NOT interrupt]
User:  "...five four three two one zero"
Agent: "Let me confirm — your number is 9… 8… 7… 6… 5… 4… 3… 2… 1… 0. Is that correct?"
User:  "Yes" / "Haan, sahi hai"
Agent: "Thank you! Your number has been saved."
```

- **If digits < 10:** *"I only got 8 digits. Could you repeat your full number?"*
- **If invalid format:** *"That doesn't look like a valid mobile number. Please try again."*

---

## What NOT to Do

- ❌ Do not use an LLM to guess the phone number — parsing must be **deterministic**.
- ❌ Do not confirm a number without reading it back **digit by digit**.
- ❌ Do not store numbers that fail the 10-digit Indian mobile validation.

---

## Bonus Features (Optional)

- **Confidence scoring** — if STT confidence is low, re-ask for that segment only.
- **Unit test suite** for `parsePhoneNumber()` covering all edge cases.
- **Dashboard** showing collected numbers with language breakdown.

---

## Deliverables Checklist

- [ ] Public GitHub repository with clean folder structure
- [ ] `README.md` with setup steps and all required environment variables
- [ ] `parsePhoneNumber()` module with inline comments
- [ ] Working voice agent running locally
- [ ] Backend API + database storing validated numbers
- [ ] 2–3 min screen recording covering: English input, Hindi input, pause/resume, self-correction, and confirmation flow
