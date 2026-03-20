# Session Summary: 2026-03-20

## Objective
Create a telemetry-free, privacy-hardened fork of OpenCode.

## Actions Taken

### 1. Codebase Review
- Explored 19-package monorepo (TypeScript/Bun/Effect)
- Identified all network calls and telemetry sources
- Documented architecture in `2026-03-20-codebase-overview.md`

### 2. Telemetry Removed

| Component | File | Change |
|-----------|------|--------|
| PostHog analytics | `script/stats.ts` | Deleted sendToPostHog calls |
| Honeycomb metrics | `packages/console/function/src/log-processor.ts` | Removed fetch to api.honeycomb.io |
| OpenTelemetry | `src/session/llm.ts`, `src/agent/agent.ts` | Removed experimental_telemetry blocks |
| OpenTelemetry config | `src/config/config.ts` | Removed openTelemetry option |
| Turborepo telemetry | `package.json` | Added TURBO_TELEMETRY_DISABLED=1 |

### 3. External Services Disabled

| Service | Files | Change |
|---------|-------|--------|
| Exa MCP (codesearch) | `src/tool/codesearch.ts` | Deleted |
| Exa MCP (websearch) | `src/tool/websearch.ts` | Deleted |
| WebFetch tool | `src/tool/registry.ts` | Removed from registry |
| Share feature | `src/share/share-next.ts` | Hardcoded disabled=true |
| Remote config | `src/config/config.ts` | Removed wellknown fetch loop |
| Account/console | `src/index.ts` | Removed ConsoleCommand |
| GitHub App auth | `github/index.ts`, `src/cli/cmd/github.ts` | Requires PAT, disabled api.opencode.ai |

### 4. Security Hardening

| Risk | File | Change |
|------|------|--------|
| Project config injection | `src/flag/flag.ts` | OPENCODE_DISABLE_PROJECT_CONFIG = true |

### 5. UI Cleanup
- Removed WebFetch, CodeSearch, WebSearch components from TUI (`src/cli/cmd/tui/routes/session/index.tsx`)
- Removed corresponding handlers from CLI run command (`src/cli/cmd/run.ts`)

## Files Modified (Summary)
- 15+ files edited
- 4 files deleted (codesearch.ts, codesearch.txt, websearch.ts, websearch.txt)

## What Still Works
- Direct Anthropic API (ANTHROPIC_API_KEY)
- Direct OpenAI API (OPENAI_API_KEY)
- Local models (Ollama, LM Studio, etc.)
- All local tools (grep, glob, read, write, edit, bash, etc.)
- GitHub Actions with PAT auth (USE_GITHUB_TOKEN=true)
- LSP language servers (downloaded on-demand)
- Global user config (~/.config/opencode/)

## What's Disabled
- All telemetry (PostHog, Honeycomb, OpenTelemetry)
- Share feature (no session uploads)
- Remote config fetching
- Project .opencode/ directory loading
- WebFetch, CodeSearch, WebSearch tools
- GitHub App token exchange
- Account login commands

## Remaining Considerations (Not Addressed)
- models.dev API fetch (can disable with OPENCODE_DISABLE_MODELS_FETCH)
- LSP server downloads (functional, not telemetry)
- Ripgrep binary download (functional)
- LLM provider calls (unavoidable)

## How to Run
```bash
alias opencode='bun run --cwd /home/ad/code/opencode dev'
opencode ~/code/your-project
# or from project dir:
opencode .
```

## Commit Message
See below.
