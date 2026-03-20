# OpenCode Codebase Overview
**Date:** 2026-03-20
**Reviewer:** Claude Opus 4.5

---

## Project Summary

OpenCode is an open-source, provider-agnostic AI coding agent. Written in TypeScript/Bun, it supports 25+ LLM providers and offers TUI, web, and desktop interfaces.

- **Version:** 1.2.27
- **License:** MIT
- **Runtime:** Bun 1.3+
- **Monorepo:** Turbo

---

## Directory Structure

```
packages/           # 19 workspace packages
├── opencode/       # Core CLI & server (35K+ lines)
├── app/            # Web UI (SolidJS, Vite)
├── web/            # Public website (Astro)
├── console/        # Admin/billing dashboard (SolidStart, Stripe)
├── desktop/        # Tauri desktop app
├── desktop-electron/
├── ui/             # Shared component library
├── sdk/js/         # Generated TypeScript SDK
├── plugin/         # Plugin system
├── function/       # Cloudflare Workers
├── enterprise/     # Enterprise features
├── extensions/     # IDE extensions (Zed)
└── ...
infra/              # SST infrastructure as code
script/             # Build utilities
```

---

## Core Architecture Layers

### Layer 1: CLI (`packages/opencode/src/cli/`)
Yargs-based command parser with 23 commands: `run`, `serve`, `web`, `acp`, `mcp`, `tui`, `pr`, `github`, etc.

### Layer 2: Server (`packages/opencode/src/server/`)
Hono HTTP server with routes for TUI, sessions, files, providers, MCP, permissions.

### Layer 3: Agent System (`packages/opencode/src/agent/`, `src/session/`)
Three built-in agents: `build` (primary), `plan` (read-only), `general` (subagent). Manages conversation state, compaction, summarization.

### Layer 4: Provider Integration (`packages/opencode/src/provider/`)
Abstraction layer for 25+ LLMs: Anthropic, OpenAI, Google, Groq, Mistral, OpenRouter, GitLab, etc.

### Layer 5: Tool System (`packages/opencode/src/tool/`)
50+ tools: file ops (`read`, `write`, `edit`, `glob`), code analysis (`codesearch`, `grep`, `lsp`), execution (`bash`, `batch`), web (`webfetch`, `websearch`).

### Layer 6: Storage (`packages/opencode/src/storage/`)
SQLite backend via Drizzle ORM. Platform-specific modules for Bun/Node.

### Layer 7: Support Services
- **LSP** (`src/lsp/`): Language Server Protocol
- **MCP** (`src/mcp/`): Model Context Protocol
- **Skills** (`src/skill/`): Extensible tool discovery
- **Plugin** (`src/plugin/`): Plugin sandboxing
- **Auth** (`src/auth/`): Authentication
- **ACP** (`src/acp/`): Agent Control Protocol

---

## Key Dependencies

| Category | Library |
|----------|---------|
| Runtime | Bun, TypeScript 5.8 |
| Effects | Effect 4.0.0-beta.35 |
| HTTP | Hono 4.10 |
| Frontend | SolidJS 1.9, TailwindCSS 4.1 |
| Database | Drizzle ORM 1.0-beta |
| AI SDK | Vercel AI SDK 5.0.124 |
| Build | Turbo 2.8, Vite 7.1 |
| IaC | SST 3.18 |

---

## Data Flow

```
CLI Input → [TUI | Web | API] → Command Router
    ↓
Agent System → Provider (LLM) → Session State
    ↓
Permission Check → Tool Execution
    ↓
Workspace Context → Project/Files → Database (SQLite)
```

---

## Package Dependencies

```
opencode (core)
├── sdk (types)
├── util (shared)
├── plugin (extensibility)
└── providers (LLMs)

app (web UI)
├── ui (components)
├── sdk
└── util

console (admin)
├── ui
└── PlanetScale DB

desktop (Tauri)
├── app
└── ui
```

---

## TELEMETRY AND NETWORK CALLS

### 1. PostHog Analytics (Build Script Only)
**File:** `script/stats.ts:1-29`
**Endpoint:** `https://us.i.posthog.com/i/v0/e/`
**Env:** `POSTHOG_KEY`
**Data:** Download counts from GitHub/npm releases
**Note:** Development/build-time only, not in main app.

### 2. Honeycomb Observability (Console/API)
**File:** `packages/console/function/src/log-processor.ts:52-61`
**Endpoint:** `https://api.honeycomb.io/1/batch/zen`
**Env:** `HONEYCOMB_API_KEY`
**Data:**
- Cloudflare geolocation (continent, country, city, region, timezone, lat/lon, IP)
- Request duration, sizes, status codes
- LLM error codes/messages
- Provider, session ID, model info

**Related:**
- `packages/console/app/src/routes/zen/util/logger.ts`
- `packages/console/app/src/routes/zen/util/handler.ts:92-236`

### 3. OpenTelemetry (Optional, User-Configurable)
**Files:**
- `packages/opencode/src/session/llm.ts:278-284`
- `packages/opencode/src/agent/agent.ts:298-303`
- `packages/opencode/src/config/config.ts:1213-1216`

**Config:** `experimental.openTelemetry` (boolean)
**Data:** `userId` (username), `sessionId`
**Note:** Opt-in via config.

### 4. Account Server Integration
**File:** `packages/opencode/src/account/effect.ts:180-295`
**Endpoints:**
- `{account.url}/api/orgs`
- `{account.url}/api/user`
- `{account.url}/api/config`
- `{server}/auth/device/token`

**Note:** User-configured servers only.

### 5. OpenCode API (GitHub Integration)
**Files:**
- `packages/opencode/src/cli/cmd/github.ts:366,738`
- `github/index.ts:377,386`

**Endpoints:**
- `https://api.opencode.ai/get_github_app_installation`
- `https://api.opencode.ai/exchange_github_app_token`
- `https://api.opencode.ai/exchange_github_app_token_with_pat`

### 6. External Tool Downloads
**File:** `packages/opencode/src/lsp/server.ts`
LSP servers fetched from GitHub releases, HashiCorp, JetBrains CDN.

### 7. MCP Search Servers
**Files:**
- `packages/opencode/src/tool/codesearch.ts` → `https://mcp.exa.ai`
- `packages/opencode/src/tool/websearch.ts` → `https://mcp.exa.ai`

---

## Summary of External Network Calls

| Service | Purpose | User-Controlled |
|---------|---------|-----------------|
| PostHog | Build metrics | Dev env only |
| Honeycomb | Console observability | Server-side only |
| OpenTelemetry | Telemetry export | Opt-in config |
| api.opencode.ai | GitHub auth | Required for GH features |
| Exa MCP | Code/web search | Required for search tools |
| LSP downloads | Language servers | On-demand |

---

## Observations

1. **Core CLI (`packages/opencode`) has minimal telemetry** - only optional OpenTelemetry via config flag.
2. **Console (`packages/console`) has production observability** via Honeycomb.
3. **PostHog is build-script only**, not shipped in the app.
4. **No Sentry, Mixpanel, Amplitude, or similar user-tracking analytics found in the core.**
5. **Privacy policy references tracking tools and opt-out** at `packages/console/app/src/routes/legal/privacy-policy/`.

---

## TELEMETRY REMOVAL CHANGES (Applied)

The following changes were made to create a telemetry-free build:

### Files Deleted
- `packages/opencode/src/tool/codesearch.ts` - Exa MCP external search
- `packages/opencode/src/tool/codesearch.txt` - Description file
- `packages/opencode/src/tool/websearch.ts` - Exa MCP external search
- `packages/opencode/src/tool/websearch.txt` - Description file

### Files Modified

| File | Change |
|------|--------|
| `packages/opencode/src/tool/registry.ts` | Removed WebSearchTool/CodeSearchTool imports and registration |
| `packages/opencode/src/session/llm.ts` | Removed `experimental_telemetry` block |
| `packages/opencode/src/agent/agent.ts` | Removed `experimental_telemetry` block |
| `packages/opencode/src/config/config.ts` | Removed `openTelemetry` config option |
| `packages/opencode/src/cli/cmd/run.ts` | Removed codesearch/websearch UI handlers |
| `packages/opencode/src/index.ts` | Removed ConsoleCommand (account login) |
| `script/stats.ts` | Removed PostHog telemetry calls |
| `github/index.ts` | Disabled api.opencode.ai token exchange, requires GITHUB_TOKEN |
| `packages/opencode/src/cli/cmd/github.ts` | Disabled GitHub App install flow, disabled OIDC token exchange |
| `packages/console/function/src/log-processor.ts` | Removed Honeycomb metrics |
| `packages/opencode/src/share/share-next.ts` | Permanently disabled share feature |
| `packages/opencode/src/cli/cmd/tui/routes/session/index.tsx` | Removed WebFetch, CodeSearch, WebSearch components |

### Additional Notes
- `webfetch.ts` still exists but is not registered - tool unavailable to agent

### Behavior Changes

| Feature | Before | After |
|---------|--------|-------|
| OpenTelemetry | Opt-in via config | Removed entirely |
| PostHog analytics | Sent on build stats | Removed |
| Honeycomb metrics | Console observability | Removed |
| Exa code/web search | Available for opencode.ai users | Removed |
| GitHub App auth | api.opencode.ai token exchange | Requires PAT via GITHUB_TOKEN |
| Account login | `opencode console login` command | Command removed |
| Share feature | Uploads sessions to opncd.ai | Permanently disabled |
| WebFetch tool | Fetches arbitrary URLs | Tool removed |

### What Still Works
- Direct Anthropic API (`ANTHROPIC_API_KEY`)
- Direct OpenAI API (`OPENAI_API_KEY`)
- Local models (Ollama, LM Studio, etc.)
- All local tools (grep, glob, read, write, edit, bash, etc.)
- GitHub Actions with PAT auth (`USE_GITHUB_TOKEN=true`)

### Build Tool Telemetry
Turborepo telemetry disabled via `TURBO_TELEMETRY_DISABLED=1` in package.json scripts.

---

*End of overview.*
