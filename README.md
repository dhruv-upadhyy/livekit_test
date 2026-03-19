# LiveKit Voice Provider Demo

Minimal Python voice agent built on LiveKit Agents with env-selectable providers:

- Cerebras or Groq for the LLM
- AssemblyAI or Groq for STT
- Cartesia, Groq, or ElevenLabs for TTS

## Current provider support

The worker in `src/agent.py` reads these env vars:

- `LLM_PROVIDER`: `cerebras` or `groq`
- `STT_PROVIDER`: `assemblyai` or `groq`
- `TTS_PROVIDER`: `cartesia`, `groq`, or `elevenlabs`

Defaults:

- LLM: Cerebras
- STT: AssemblyAI
- TTS: Cartesia

## Setup

1. Sync dependencies after the provider additions:

```bash
uv sync
```

2. Copy the env file and set the keys you need for your chosen providers:

```bash
cp .env.example .env.local
```

3. Download local model files used by VAD and turn detection:

```bash
uv run src/agent.py download-files
```

4. Start the worker:

```bash
uv run src/agent.py dev
```

## Example configs

### Cerebras + AssemblyAI + ElevenLabs

```env
LLM_PROVIDER=cerebras
STT_PROVIDER=assemblyai
TTS_PROVIDER=elevenlabs
```

### Groq for LLM and STT + ElevenLabs for TTS

```env
LLM_PROVIDER=groq
STT_PROVIDER=groq
TTS_PROVIDER=elevenlabs
```

### Full Groq speech and reasoning stack

```env
LLM_PROVIDER=groq
STT_PROVIDER=groq
TTS_PROVIDER=groq
```

## Notes

- Groq and ElevenLabs are loaded lazily, so after changing dependencies you must run `uv sync`.
- If turn detector assets are missing, the worker logs a warning and continues without turn detection.
- `uv run src/agent.py console` still requires PortAudio on the host machine.

## Relevant docs

- LiveKit Agents overview: https://docs.livekit.io/agents/
- Voice AI quickstart: https://docs.livekit.io/agents/start/voice-ai/
- Cerebras LLM integration: https://docs.livekit.io/agents/models/llm/cerebras/
- Groq LLM integration: https://docs.livekit.io/agents/integrations/llm/groq
- Groq TTS integration: https://docs.livekit.io/agents/models/tts/plugins/groq/
- ElevenLabs TTS integration: https://docs.livekit.io/agents/models/tts/plugins/elevenlabs/
- Python SDK reference: https://docs.livekit.io/reference/python/livekit/index.html
