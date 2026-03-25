# Remote Ollama Setup: Tux → remote-host

**Date:** 2026-03-25
**Goal:** Run OpenCode on tux (laptop), inference on remote-host (GPU server), programmatic API access

## Steps & Decisions

1. **Network layer choice**: Tailscale direct vs SSH tunnel
   - **Decision**: Tailscale direct (no tunnel session management, always-on)
   - Configure Ollama on remote-host: `OLLAMA_HOST=0.0.0.0`

2. **Tailscale Serve conflict**: Discovered tailscaled binds port 11434, blocking Ollama startup
   - **Decision**: Skip Tailscale Serve entirely—unnecessary for private tux↔remote-host traffic
   - Access Ollama directly via remote-host's Tailscale IP

3. **OpenCode Ollama configuration**: Two methods available
   - Environment variable: `OLLAMA_HOST=http://<remote-host-ip>:11434`
   - Config file: `~/.config/opencode/opencode.json` with `baseURL` in provider options
   - **Decision**: Environment variable (simpler, no file to maintain)

4. **Verify connectivity**: `curl http://<remote-host-ip>:11434/api/tags` returns model list ✓

5. **Programmatic access options**:
   - Direct Ollama API (raw, no session management)
   - OpenCode SDK (`@opencode-ai/sdk`)
   - OpenCode CLI with `--format json`
   - OpenCode HTTP server
   - **Decision**: OpenCode HTTP server + SDK/curl—provides session management, model switching, conversation persistence

6. **Run OpenCode as server**:
   ```bash
   OLLAMA_HOST=http://<remote-host-ip>:11434 opencode serve --port 4096
   ```

7. **Model switching**: Per-prompt via `model` field in request body
   - `{ "providerID": "ollama", "modelID": "<model-name>" }`
   - Conversation context preserved across model switches

## Revised Decision: Direct Ollama vs OpenCode

After further analysis:
- **Ollama is stateless**—client maintains conversation history, sends full message array each request
- Model switching is client-side: just change `model` field, same messages array
- OpenCode adds value for file/tool capabilities, but overkill for pure multi-model chat
- **Decision**: Start with direct Ollama API. Add OpenCode layer later when tools needed.

## Lessons Learned

8. **OpenCode path confusion**: Running `opencode serve` from within the opencode source tree causes path errors. Run from a different project directory.

9. **API endpoint gotcha**: Initial 404 on `/api/chat` was due to wrong model name (`llama3` doesn't exist on remote-host). Always verify available models first:
   ```bash
   curl http://<remote-host-ip>:11434/api/tags
   ```

10. **Available models on remote-host**: qwen3 (0.6b, 1.7b, 8b variants), deepseek-r1:8b, phi4-reasoning:14b, nemotron-3-nano:30b, devstral-small-2:24b, ministral-3:8b, granite4:3b, glm-4.7-flash, lfm2.5-thinking:1.2b

11. **Working test script**: `scripts/test_ollama.py` — uses uv for venv, `/api/chat` endpoint, multi-turn conversation confirmed working.

## Ollama API Quick Reference

| Action | Endpoint | Notes |
|--------|----------|-------|
| List models | `GET /api/tags` | Verify connectivity + available models |
| Single completion | `POST /api/generate` | Simpler, single-turn |
| Multi-turn chat | `POST /api/chat` | Pass full `messages` array each request |

## Multi-turn Conversation Pattern

```python
messages = []
messages.append({"role": "user", "content": "first prompt"})
response1 = chat(messages)  # sends to /api/chat
messages.append({"role": "assistant", "content": response1})
messages.append({"role": "user", "content": "follow-up"})
response2 = chat(messages)  # includes full history
```

## Files Created

- `scripts/pyproject.toml` — uv project config
- `scripts/test_ollama.py` — working multi-turn test client
- `scripts/data/` — conversation storage directory (JSON files by timestamp)

## Implementation Progress

12. **Conversation storage**: Added JSON output to `scripts/data/{timestamp}.json`. Required `mkdir(exist_ok=True)` before write.

13. **Per-message model tracking**: Each assistant response now includes `"model"` field. Required stripping model field before sending to API (Ollama doesn't expect it in messages array).

14. **Model switching mid-conversation**: Confirmed working. First prompt uses `qwen3:8b`, second uses `qwen3:1.7b`. Both models see full conversation history.

15. **Temperature metadata**: Added `temperature` parameter to chat function. Stored per-response alongside model. First prompt uses `temp=0.3` (deterministic), second uses `temp=0.9` (creative).

## Current Message Schema

```json
{
  "role": "assistant",
  "content": "response text",
  "model": "qwen3:8b",
  "temperature": 0.3
}
```

User messages have only `role` and `content`. Assistant messages include inference metadata.

## Other Ollama Options Available

- `top_p` — nucleus sampling threshold
- `top_k` — limits token selection
- `seed` — for reproducibility
- `num_ctx` — context window size
- `num_predict` — max tokens to generate

## Batch Processing Capabilities

16. **File-based prompt input**: Reads prompts from text file (one per line). Currently: `scripts/data/testdata1.txt`

17. **Multiple runs**: Executes full prompt sequence N times (currently 2). Each run is a fresh conversation with full context accumulation.

18. **Configurable model switching point**: `SWITCH_AFTER` constant controls when model switches mid-run. Prompts before threshold use MODEL_1, after use MODEL_2.

19. **Per-run output files**: Each run saved separately with timestamp and run number: `{timestamp}_run1.json`, `{timestamp}_run2.json`

## Current Script Capabilities

| Feature | Status |
|---------|--------|
| Remote Ollama via Tailscale | ✓ |
| Multi-turn conversation | ✓ |
| Model switching mid-conversation | ✓ |
| Per-response metadata (model, temp) | ✓ |
| Batch prompts from file | ✓ |
| Multiple runs | ✓ |
| JSON output with timestamps | ✓ |

## Next Steps

- Add CLI arguments for prompts file, models, run count
- Add seed for reproducible experiments
- Build reusable client class
