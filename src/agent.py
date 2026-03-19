import logging
import os
from typing import Any

from dotenv import load_dotenv
from livekit.agents import Agent, AgentSession, JobContext, RoomInputOptions, WorkerOptions, cli
from livekit.plugins import noise_cancellation, openai, silero
from livekit.plugins.turn_detector.multilingual import MultilingualModel


load_dotenv(".env.local")
logger = logging.getLogger(__name__)


def _env(name: str, default: str) -> str:
    value = os.getenv(name, default).strip()
    return value or default


def build_llm() -> Any:
    provider = _env("LLM_PROVIDER", "cerebras").lower()

    if provider == "cerebras":
        return openai.LLM.with_cerebras(
            model=_env("CEREBRAS_MODEL", "llama-3.3-70b"),
            api_key=os.getenv("CEREBRAS_API_KEY"),
        )

    if provider == "groq":
        from livekit.plugins import groq

        return groq.LLM(
            model=_env("GROQ_LLM_MODEL", "llama-3.3-70b-versatile"),
            api_key=os.getenv("GROQ_API_KEY"),
        )

    raise ValueError(f"Unsupported LLM_PROVIDER: {provider}")


def build_stt() -> Any:
    provider = _env("STT_PROVIDER", "assemblyai").lower()

    if provider == "assemblyai":
        return _env("ASSEMBLYAI_STT_MODEL", "assemblyai/universal-streaming:en")

    if provider == "groq":
        from livekit.plugins import groq

        return groq.STT(
            model=_env("GROQ_STT_MODEL", "whisper-large-v3-turbo"),
            language=_env("GROQ_STT_LANGUAGE", "en"),
            api_key=os.getenv("GROQ_API_KEY"),
        )

    raise ValueError(f"Unsupported STT_PROVIDER: {provider}")


def build_tts() -> Any:
    provider = _env("TTS_PROVIDER", "cartesia").lower()

    if provider == "cartesia":
        return _env(
            "CARTESIA_TTS_MODEL",
            "cartesia/sonic-2:9626c31c-bec5-4cca-baa8-f8ba9e84c8bc",
        )

    if provider == "groq":
        from livekit.plugins import groq

        return groq.TTS(
            model=_env("GROQ_TTS_MODEL", "canopylabs/orpheus-v1-english"),
            voice=_env("GROQ_TTS_VOICE", "autumn"),
            api_key=os.getenv("GROQ_API_KEY"),
        )

    if provider == "elevenlabs":
        from livekit.plugins import elevenlabs

        return elevenlabs.TTS(
            model=_env("ELEVENLABS_TTS_MODEL", "eleven_turbo_v2_5"),
            voice_id=_env("ELEVENLABS_VOICE_ID", "l7kNoIfnJKPg7779LI2t"),
            api_key=os.getenv("ELEVENLABS_API_KEY"),
        )

    raise ValueError(f"Unsupported TTS_PROVIDER: {provider}")


class DemoAssistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=(
                "You are a concise, helpful voice assistant built for a LiveKit demo. "
                "Speak naturally, keep responses short, and ask one follow-up question "
                "when the user intent is unclear."
            )
        )


async def entrypoint(ctx: JobContext) -> None:
    try:
        turn_detection = MultilingualModel()
    except Exception as exc:
        logger.warning("turn detector unavailable, continuing without it: %s", exc)
        turn_detection = None

    session = AgentSession(
        stt=build_stt(),
        llm=build_llm(),
        tts=build_tts(),
        vad=silero.VAD.load(),
        turn_detection=turn_detection,
    )

    await ctx.connect()

    await session.start(
        room=ctx.room,
        agent=DemoAssistant(),
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )

    await session.generate_reply(
        instructions=(
            "Greet the user, mention which realtime providers are configured for speech "
            "and reasoning, and invite them to try a short question."
        )
    )


if __name__ == "__main__":
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
        )
    )
