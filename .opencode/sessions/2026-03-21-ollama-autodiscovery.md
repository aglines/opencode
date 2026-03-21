# Session: Ollama Auto-Discovery Implementation

**Date:** 2026-03-21
**Goal:** Auto-discover Ollama models on opencode startup without manual config

## Problem Statement

User had Ollama running locally with models pulled (`ollama list` showed models), but opencode didn't show them. Required manual configuration in `~/.config/opencode/opencode.json` for each model.

## Key Findings

1. **Local model servers must be running** - Ollama, LM Studio, etc. are separate processes that serve an API. opencode is just a client.

2. **Ollama runs as systemd service** - `systemctl status ollama` shows it's active. No need to manually run `ollama serve`.

3. **opencode config structure** - User had `ollama` provider pointing to remote `remote-host:11434`, not localhost. Renamed to `ollama-remote-host` and added `ollama-local`.

4. **Small models lack tool support** - DeepSeek Coder 1.3B returned "does not support tools". Models under 3B generally unreliable for tool calling. Recommended `qwen2.5:3b` as smallest viable option.

5. **CUSTOM_LOADERS limitation** - Initial implementation added Ollama to `CUSTOM_LOADERS`, but line 1165-1168 skips providers not in models.dev database:
   ```typescript
   if (!data) {
     log.error("Provider does not exist in model list " + providerID)
     continue
   }
   ```

## Implementation Decisions

1. **Direct discovery, not CUSTOM_LOADERS** - Since Ollama isn't in models.dev, we bypass CUSTOM_LOADERS entirely and run discovery directly after GitLab's discovery block.

2. **Environment variable support** - `OLLAMA_HOST` overrides default `http://localhost:11434`

3. **Timeout strategy** - 2-second timeout for availability check to avoid blocking startup

4. **Silent failure** - If Ollama unreachable, log debug message and continue (no user-facing error)

5. **Model capabilities** - Set `toolcall: true` by default (most Ollama models support it), other capabilities conservative

## Code Changes

**File:** `packages/opencode/src/provider/provider.ts`

Added ~70 lines after GitLab discovery (around line 1320):
- Check Ollama availability via `/api/tags`
- Create "Ollama (local)" provider if models found
- Transform each model into opencode's Model format
- Use `@ai-sdk/openai-compatible` npm package

## Testing

1. Verify Ollama running: `curl http://localhost:11434/api/tags`
2. Run opencode: `cd ~/code/opencode && bun run dev`
3. Check for "Ollama (local)" provider with auto-discovered models
