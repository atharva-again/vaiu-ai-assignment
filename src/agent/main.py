import os
import logging
import time

from dotenv import load_dotenv
from livekit.agents import (
    AgentSession,
    JobContext,
    TurnHandlingOptions,
    UserInputTranscribedEvent,
    cli,
)
from livekit.agents.voice.events import FunctionToolsExecutedEvent
from livekit.agents.worker import AgentServer
from livekit.plugins import elevenlabs, groq, sarvam, silero
from livekit.plugins.elevenlabs.tts import VoiceSettings

from src.agent.agent import FlowState, PhoneCollectionAgent
from src.agent import prompts
from src.parser.parse_phone import parse_phone_number

load_dotenv()

server = AgentServer()
logger = logging.getLogger(__name__)


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(
        f"Invalid boolean for {name}: {value!r}. Use true/false, 1/0, yes/no, on/off."
    )


def _get_stt_language() -> str:
    return os.getenv("SARVAM_LANGUAGE", "unknown").strip()


def _get_stt_model() -> str:
    return os.getenv("SARVAM_MODEL", "saaras:v3").strip().lower()


def _get_stt_mode() -> str:
    return os.getenv("SARVAM_MODE", "codemix").strip().lower()


def _get_stt_flush_signal() -> bool:
    return _env_bool("SARVAM_FLUSH_SIGNAL", True)


def _resolve_stt_config() -> tuple[str, str, str, bool]:
    language = _get_stt_language()
    model = _get_stt_model()
    mode = _get_stt_mode()
    flush_signal = _get_stt_flush_signal()
    return language, model, mode, flush_signal


def _get_tts_language() -> str:
    return os.getenv("SARVAM_TTS_LANGUAGE", "en-IN").strip()


def _get_tts_model() -> str:
    return os.getenv("SARVAM_TTS_MODEL", "bulbul:v3").strip().lower()


def _get_tts_speaker() -> str | None:
    speaker = os.getenv("SARVAM_TTS_SPEAKER", "ritu").strip()
    return speaker or None


def _get_eleven_voice_id() -> str:
    return os.getenv("ELEVEN_VOICE_ID", "mCQMfsqGDT6IDkEKR20a").strip()


def _get_max_unclear_turns() -> int:
    raw = os.getenv("MAX_UNCLEAR_TURNS", "2").strip()
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError(f"Invalid integer for MAX_UNCLEAR_TURNS: {raw!r}.") from exc

    return max(1, min(value, 5))


@server.rtc_session()
async def entrypoint(ctx: JobContext) -> None:
    stt_language, stt_model, stt_mode, stt_flush_signal = _resolve_stt_config()
    eleven_voice_id = _get_eleven_voice_id()
    max_unclear_turns = _get_max_unclear_turns()

    logger.info(
        "Using Sarvam STT config: model=%s language=%s mode=%s flush_signal=%s",
        stt_model,
        stt_language,
        stt_mode,
        stt_flush_signal,
    )
    logger.info(
        "Using ElevenLabs TTS config: voice_id=%s",
        eleven_voice_id,
    )

    llm = groq.LLM(model="openai/gpt-oss-120b")

    session = AgentSession(
        vad=silero.VAD.load(),
        llm=llm,
        stt=sarvam.STT(
            model=stt_model,
            language=stt_language,
            mode=stt_mode,
            flush_signal=stt_flush_signal,
        ),
        tts=elevenlabs.TTS(
            voice_id=eleven_voice_id,
            model="eleven_flash_v2_5",
            enable_ssml_parsing=True,
            voice_settings=VoiceSettings(
                speed=0.95,
                stability=0.5,
                similarity_boost=0.8,
            ),
        ),
        turn_handling=TurnHandlingOptions(
            endpointing={
                "mode": "dynamic",
                "min_delay": 0.6,
                "max_delay": 4.0,
            },
            interruption={
                "enabled": True,
                "mode": "adaptive",
                "min_duration": 0.25,
                "min_words": 1,
                "resume_false_interruption": True,
                "false_interruption_timeout": 1.2,
                "discard_audio_if_uninterruptible": True,
            },
        ),
    )

    backend_url = os.getenv("BACKEND_URL", "http://localhost:8000")
    agent = PhoneCollectionAgent(backend_url=backend_url)
    last_forced_reply: tuple[str, float] = ("", 0.0)
    unclear_turn_count = 0

    def _tool_reply_for_save_result(raw_output: str) -> str:
        output = raw_output.strip()

        if output == "Saved successfully.":
            return prompts.SAVED
        if output == "Save failed. Try again.":
            return prompts.SAVE_FAILED
        if output == "Phone number already saved for this confirmation.":
            return "Your number is already saved."
        if output == "I did not get a clear confirmation yet.":
            return "I did not get a clear confirmation yet. Please confirm once more."
        if output == "Please confirm the number first.":
            return "Please confirm the number first, then I will save it."
        if output == "No phone number to save. Collect one first.":
            return (
                "I don't have a number to save yet. Please tell me your number first."
            )

        return prompts.TOOL_ERROR

    @session.on("user_input_transcribed")
    def on_user_input_transcribed(event: UserInputTranscribedEvent):
        nonlocal unclear_turn_count
        if event.is_final:
            logger.info(
                "[STT] user_transcript=%s | language=%s",
                event.transcript,
                event.language,
            )
            agent.set_last_user_input(event.transcript, event.language)

            if agent.state != FlowState.COLLECTING:
                unclear_turn_count = 0
                return

            parsed = parse_phone_number(event.transcript)
            if parsed["parsed"] or parsed["correction_detected"]:
                unclear_turn_count = 0
                return

            unclear_turn_count += 1
            if unclear_turn_count < max_unclear_turns:
                return

            unclear_turn_count = 0
            logger.info(
                "[STT] bounded retry prompt triggered after %s unclear turns",
                max_unclear_turns,
            )
            session.generate_reply(
                instructions=prompts.RETRY,
                allow_interruptions=True,
            )

    @session.on("conversation_item_added")
    def on_conversation_item_added(event):
        item = event.item
        if item.role == "assistant" and item.text_content:
            logger.info("[LLM] agent_response=%s", item.text_content)

    @session.on("speech_created")
    def on_speech_created(event):
        logger.info(
            "[TTS] speech_created source=%s user_initiated=%s",
            event.source,
            event.user_initiated,
        )

    @session.on("function_tools_executed")
    def on_function_tools_executed(event: FunctionToolsExecutedEvent):
        nonlocal last_forced_reply
        for function_call, function_output in event.zipped():
            if function_call.name != "save_phone_number":
                continue

            event.cancel_tool_reply()
            output_text = function_output.output if function_output else ""
            forced_reply = _tool_reply_for_save_result(output_text)

            now = time.monotonic()
            last_text, last_ts = last_forced_reply
            if forced_reply == last_text and now - last_ts < 1.5:
                logger.info(
                    "[TOOL] save_phone_number duplicate forced reply suppressed output=%s",
                    output_text,
                )
                return

            last_forced_reply = (forced_reply, now)
            logger.info(
                "[TOOL] save_phone_number output=%s forced_reply=%s",
                output_text,
                forced_reply,
            )
            session.generate_reply(
                instructions=forced_reply,
                allow_interruptions=True,
            )
            return

    await session.start(
        agent=agent,
        room=ctx.room,
    )


if __name__ == "__main__":
    cli.run_app(server)
