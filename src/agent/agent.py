import asyncio
import json
import logging
import re
import time
from enum import Enum

import httpx
from livekit.agents import Agent
from livekit.agents.llm.tool_context import function_tool
from livekit.agents.voice.events import RunContext

from src.agent import prompts
from src.parser.parse_phone import parse_phone_number

logger = logging.getLogger("phone_agent")


class FlowState(str, Enum):
    COLLECTING = "collecting"
    READY_TO_CONFIRM = "ready_to_confirm"
    SAVED = "saved"


class PhoneCollectionAgent(Agent):
    def __init__(self, backend_url: str = "http://localhost:8000"):
        super().__init__(instructions=prompts.SYSTEM_INSTRUCTIONS)
        self.backend_url = backend_url
        self._save_lock = asyncio.Lock()
        self._reset()

    async def on_enter(self) -> None:
        self._reset()
        await self.session.say(prompts.GREETING, allow_interruptions=True)

    def _reset(self) -> None:
        self.state: FlowState = FlowState.COLLECTING
        self.phone_number: str | None = None
        self.accumulated_digits: str = ""
        self.raw_transcript: str = ""
        self.last_user_transcript: str = ""
        self.last_stt_language: str = ""
        self.preferred_language: str = "en"
        self.detected_language: str = "en"
        self.save_attempted_for_number: str | None = None
        self.confirmation_prompt: str = ""
        self.last_save_result: str = ""
        self.last_save_attempt_at: float = 0.0
        self.last_save_attempt_number: str | None = None

    def set_last_user_input(self, transcript: str, stt_language: str | None) -> None:
        self.last_user_transcript = transcript.strip()
        self.last_stt_language = (stt_language or "").strip().lower()
        normalized = self._normalize_language(self.last_stt_language)
        if normalized is not None:
            self.preferred_language = normalized

    def _normalize_language(self, language: str | None) -> str | None:
        if not language:
            return None
        value = language.strip().lower()
        if value.startswith("hi"):
            return "hi"
        if value.startswith("en"):
            return "en"
        return None

    def _update_preferred_language(self, parser_language: str) -> None:
        self.detected_language = parser_language
        stt_lang = self._normalize_language(self.last_stt_language)
        if stt_lang in {"en", "hi"}:
            self.preferred_language = stt_lang
            return
        if parser_language == "hi":
            self.preferred_language = "hi"
            return
        self.preferred_language = "en"

    def _digits_to_words(self, digits: str) -> str:
        mapping = prompts.DIGIT_WORDS_EN
        words = [mapping[d] for d in digits if d in mapping]
        return " ".join(words)

    def _compose_confirmation_prompt(self) -> str:
        if not self.phone_number:
            return ""
        spoken_digits = self._digits_to_words(self.phone_number)
        return f"Let me confirm your number: {spoken_digits}. Is that correct?"

    def _is_affirmative(self, transcript: str) -> bool:
        value = transcript.strip().lower()
        if not value:
            return False
        affirmative_patterns = [
            r"\byes\b",
            r"\bcorrect\b",
            r"\bright\b",
            r"\bhaan\b",
            r"\bha\b",
            r"\bsahi\b",
            r"\bbilkul\b",
            r"\bji\b",
            r"\bhmm\b",
        ]
        return any(re.search(pattern, value) for pattern in affirmative_patterns)

    @function_tool
    async def process_phone_digits(self, context: RunContext, transcript: str) -> str:
        effective_transcript = self.last_user_transcript or transcript
        result = parse_phone_number(effective_transcript)
        self.raw_transcript = effective_transcript
        self._update_preferred_language(result["language"])

        if result["correction_detected"]:
            self.state = FlowState.COLLECTING
            self.phone_number = None
            self.accumulated_digits = ""
            self.save_attempted_for_number = None
            self.confirmation_prompt = ""
            self.last_save_result = ""
            return json.dumps(
                {
                    "state": self.state.value,
                    "digits": "",
                    "count": 0,
                    "valid": False,
                    "correction": True,
                    "language": self.preferred_language,
                    "readback": "",
                }
            )

        new_digits = result["parsed"]
        if new_digits:
            combined = self.accumulated_digits + new_digits
            if len(combined) <= 10:
                self.accumulated_digits = combined
            else:
                self.accumulated_digits = new_digits

        valid = (
            len(self.accumulated_digits) == 10 and self.accumulated_digits[0] in "6789"
        )
        if valid:
            self.phone_number = self.accumulated_digits
            self.state = FlowState.READY_TO_CONFIRM
            self.save_attempted_for_number = None
            self.confirmation_prompt = self._compose_confirmation_prompt()
        else:
            self.phone_number = None
            self.state = FlowState.COLLECTING
            self.confirmation_prompt = ""
            self.last_save_result = ""

        return json.dumps(
            {
                "state": self.state.value,
                "digits": self.accumulated_digits,
                "count": len(self.accumulated_digits),
                "valid": valid,
                "correction": False,
                "language": self.preferred_language,
                "readback": self._digits_to_words(self.accumulated_digits),
                "confirmation_prompt": self.confirmation_prompt,
            }
        )

    @function_tool
    async def save_phone_number(self, context: RunContext) -> str:
        if self.state == FlowState.SAVED and self.last_save_result:
            return self.last_save_result

        if self.state != FlowState.READY_TO_CONFIRM:
            return "Please confirm the number first."

        if not self.phone_number:
            return "No phone number to save. Collect one first."

        if not self._is_affirmative(self.last_user_transcript):
            return "I did not get a clear confirmation yet."

        if self.save_attempted_for_number == self.phone_number:
            return "Phone number already saved for this confirmation."

        now = time.monotonic()
        if (
            self.last_save_attempt_number == self.phone_number
            and now - self.last_save_attempt_at < 2.0
            and self.last_save_result
        ):
            return self.last_save_result

        async with self._save_lock:
            if self.save_attempted_for_number == self.phone_number:
                return "Phone number already saved for this confirmation."

            self.save_attempted_for_number = self.phone_number
            ok = await self._save_to_backend(
                self.phone_number,
                self.raw_transcript,
                self.detected_language,
            )
            self.last_save_attempt_number = self.phone_number
            self.last_save_attempt_at = time.monotonic()
            if ok:
                self.state = FlowState.SAVED
                self.last_save_result = "Saved successfully."
                return self.last_save_result

            self.last_save_result = "Save failed. Try again."
            self.save_attempted_for_number = None
            return self.last_save_result

    async def _save_to_backend(
        self, parsed: str, transcript: str, language: str
    ) -> bool:
        payload = {
            "raw_transcript": transcript,
            "parsed_number": parsed,
            "language": language,
        }
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.post(
                    f"{self.backend_url}/api/phone",
                    json=payload,
                )
                if resp.status_code != 201:
                    body_preview = resp.text[:400]
                    logger.error(
                        "save_phone_number backend rejected request "
                        "status=%s backend_url=%s payload=%s response_body=%s",
                        resp.status_code,
                        self.backend_url,
                        payload,
                        body_preview,
                    )
                    return False

                logger.info(
                    "save_phone_number backend success status=%s parsed_number=%s language=%s",
                    resp.status_code,
                    parsed,
                    language,
                )
                return True
        except httpx.HTTPError as exc:
            logger.exception(
                "save_phone_number HTTP error backend_url=%s payload=%s error=%s",
                self.backend_url,
                payload,
                exc,
            )
            return False
        except Exception as exc:
            logger.exception(
                "save_phone_number unexpected error backend_url=%s payload=%s error=%s",
                self.backend_url,
                payload,
                exc,
            )
            return False
