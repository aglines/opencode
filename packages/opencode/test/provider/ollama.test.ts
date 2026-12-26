import { describe, test, expect } from "bun:test"
import path from "path"

import { tmpdir } from "../fixture/fixture"
import { Instance } from "../../src/project/instance"
import { Provider } from "../../src/provider/provider"
import { ProviderID } from "../../src/provider/schema"
import { Env } from "../../src/env"

// Store original fetch to restore after each test
const originalFetch = globalThis.fetch

type MockResponses = {
  availability?: { ok?: boolean; throw?: boolean }
  models?: { data?: { models: Array<{ name: string }> }; throw?: boolean }
}

function withMockedFetch<T>(responses: MockResponses, expectedHost: string | undefined, fn: () => Promise<T>): Promise<T> {
  let callCount = 0
  const mockFetch = (async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = typeof input === "string" ? input : input.toString()

    if (expectedHost && !url.startsWith(expectedHost)) {
      throw new Error(`Expected host ${expectedHost} but got ${url}`)
    }

    // First call is availability check
    if (callCount === 0) {
      callCount++
      if (responses.availability?.throw) {
        const err = new Error("Network error")
        err.name = "AbortError"
        throw err
      }
      return {
        ok: responses.availability?.ok ?? true,
      } as Response
    }

    // Second call is models fetch
    callCount++
    if (responses.models?.throw) {
      throw new Error("Network error")
    }
    return {
      ok: true,
      json: async () => responses.models?.data ?? { models: [] },
    } as Response
  }) as typeof fetch

  globalThis.fetch = mockFetch
  return fn().finally(() => {
    globalThis.fetch = originalFetch
  })
}

describe("ollama auto-discovery", () => {
  test("discovers ollama models when server is available", async () => {
    await using tmp = await tmpdir({
      init: async (dir) => {
        await Bun.write(
          path.join(dir, "opencode.json"),
          JSON.stringify({
            $schema: "https://opencode.ai/config.json",
          }),
        )
      },
    })

    await withMockedFetch(
      {
        availability: { ok: true },
        models: {
          data: {
            models: [{ name: "llama3:latest" }, { name: "mistral:7b" }, { name: "codellama:13b" }],
          },
        },
      },
      undefined,
      async () => {
        await Instance.provide({
          directory: tmp.path,
          fn: async () => {
            const providers = await Provider.list()
            expect(providers[ProviderID.make("ollama")]).toBeDefined()
            expect(providers[ProviderID.make("ollama")].name).toBe("Ollama (local)")
            expect(providers[ProviderID.make("ollama")].models["llama3:latest"]).toBeDefined()
            expect(providers[ProviderID.make("ollama")].models["mistral:7b"]).toBeDefined()
            expect(providers[ProviderID.make("ollama")].models["codellama:13b"]).toBeDefined()
          },
        })
      },
    )
  })

  test("silently skips when ollama server is unavailable", async () => {
    await using tmp = await tmpdir({
      init: async (dir) => {
        await Bun.write(
          path.join(dir, "opencode.json"),
          JSON.stringify({
            $schema: "https://opencode.ai/config.json",
          }),
        )
      },
    })

    await withMockedFetch(
      {
        availability: { ok: false },
      },
      undefined,
      async () => {
        await Instance.provide({
          directory: tmp.path,
          fn: async () => {
            const providers = await Provider.list()
            expect(providers[ProviderID.make("ollama")]).toBeUndefined()
          },
        })
      },
    )
  })

  test("silently skips when availability check times out", async () => {
    await using tmp = await tmpdir({
      init: async (dir) => {
        await Bun.write(
          path.join(dir, "opencode.json"),
          JSON.stringify({
            $schema: "https://opencode.ai/config.json",
          }),
        )
      },
    })

    await withMockedFetch(
      {
        availability: { throw: true },
      },
      undefined,
      async () => {
        await Instance.provide({
          directory: tmp.path,
          fn: async () => {
            const providers = await Provider.list()
            expect(providers[ProviderID.make("ollama")]).toBeUndefined()
          },
        })
      },
    )
  })

  test("silently skips when no models returned", async () => {
    await using tmp = await tmpdir({
      init: async (dir) => {
        await Bun.write(
          path.join(dir, "opencode.json"),
          JSON.stringify({
            $schema: "https://opencode.ai/config.json",
          }),
        )
      },
    })

    await withMockedFetch(
      {
        availability: { ok: true },
        models: { data: { models: [] } },
      },
      undefined,
      async () => {
        await Instance.provide({
          directory: tmp.path,
          fn: async () => {
            const providers = await Provider.list()
            expect(providers[ProviderID.make("ollama")]).toBeUndefined()
          },
        })
      },
    )
  })

  test("respects OLLAMA_HOST environment variable", async () => {
    const customHost = "http://custom-ollama:5000"

    await using tmp = await tmpdir({
      init: async (dir) => {
        await Bun.write(
          path.join(dir, "opencode.json"),
          JSON.stringify({
            $schema: "https://opencode.ai/config.json",
          }),
        )
      },
    })

    await withMockedFetch(
      {
        availability: { ok: true },
        models: { data: { models: [{ name: "phi:latest" }] } },
      },
      customHost,
      async () => {
        await Instance.provide({
          directory: tmp.path,
          init: async () => {
            Env.set("OLLAMA_HOST", customHost)
          },
          fn: async () => {
            const providers = await Provider.list()
            expect(providers[ProviderID.make("ollama")]).toBeDefined()
            expect(providers[ProviderID.make("ollama")].options.baseURL).toBe(`${customHost}/v1`)
          },
        })
      },
    )
  })

  test("defaults to localhost:11434 when OLLAMA_HOST not set", async () => {
    await using tmp = await tmpdir({
      init: async (dir) => {
        await Bun.write(
          path.join(dir, "opencode.json"),
          JSON.stringify({
            $schema: "https://opencode.ai/config.json",
          }),
        )
      },
    })

    await withMockedFetch(
      {
        availability: { ok: true },
        models: { data: { models: [{ name: "gemma:latest" }] } },
      },
      "http://localhost:11434",
      async () => {
        await Instance.provide({
          directory: tmp.path,
          fn: async () => {
            const providers = await Provider.list()
            expect(providers[ProviderID.make("ollama")]).toBeDefined()
            expect(providers[ProviderID.make("ollama")].options.baseURL).toBe("http://localhost:11434/v1")
          },
        })
      },
    )
  })

  test("skips ollama when in disabled_providers", async () => {
    // Use OPENCODE_CONFIG_CONTENT since OPENCODE_DISABLE_PROJECT_CONFIG is always true
    const originalConfigContent = process.env.OPENCODE_CONFIG_CONTENT
    process.env.OPENCODE_CONFIG_CONTENT = JSON.stringify({
      disabled_providers: ["ollama"],
    })

    await using tmp = await tmpdir({
      init: async (dir) => {
        await Bun.write(
          path.join(dir, "opencode.json"),
          JSON.stringify({
            $schema: "https://opencode.ai/config.json",
          }),
        )
      },
    })

    try {
      // Even though we mock successful responses, ollama should be skipped
      // before the fetch is called because it's in disabled_providers
      await withMockedFetch(
        {
          availability: { ok: true },
          models: { data: { models: [{ name: "llama3:latest" }] } },
        },
        undefined,
        async () => {
          await Instance.provide({
            directory: tmp.path,
            fn: async () => {
              const providers = await Provider.list()
              expect(providers[ProviderID.make("ollama")]).toBeUndefined()
            },
          })
        },
      )
    } finally {
      if (originalConfigContent === undefined) {
        delete process.env.OPENCODE_CONFIG_CONTENT
      } else {
        process.env.OPENCODE_CONFIG_CONTENT = originalConfigContent
      }
    }
  })

  test("model properties are correctly populated", async () => {
    await using tmp = await tmpdir({
      init: async (dir) => {
        await Bun.write(
          path.join(dir, "opencode.json"),
          JSON.stringify({
            $schema: "https://opencode.ai/config.json",
          }),
        )
      },
    })

    await withMockedFetch(
      {
        availability: { ok: true },
        models: { data: { models: [{ name: "llama3:70b-instruct" }] } },
      },
      undefined,
      async () => {
        await Instance.provide({
          directory: tmp.path,
          fn: async () => {
            const providers = await Provider.list()
            const model = providers[ProviderID.make("ollama")].models["llama3:70b-instruct"]

            expect(model).toBeDefined()
            expect(String(model.id)).toBe("llama3:70b-instruct")
            expect(model.name).toBe("llama3:70b-instruct")
            expect(model.family).toBe("llama3")
            expect(model.api.npm).toBe("@ai-sdk/openai-compatible")
            expect(model.api.url).toBe("http://localhost:11434/v1")
            expect(model.capabilities.toolcall).toBe(true)
            expect(model.capabilities.reasoning).toBe(false)
            expect(model.capabilities.attachment).toBe(false)
            expect(model.capabilities.temperature).toBe(true)
            expect(model.capabilities.input.text).toBe(true)
            expect(model.capabilities.output.text).toBe(true)
            expect(model.cost.input).toBe(0)
            expect(model.cost.output).toBe(0)
          },
        })
      },
    )
  })

  test("handles fetch error gracefully", async () => {
    await using tmp = await tmpdir({
      init: async (dir) => {
        await Bun.write(
          path.join(dir, "opencode.json"),
          JSON.stringify({
            $schema: "https://opencode.ai/config.json",
          }),
        )
      },
    })

    // Should not throw
    await withMockedFetch(
      {
        availability: { ok: true },
        models: { throw: true },
      },
      undefined,
      async () => {
        await Instance.provide({
          directory: tmp.path,
          fn: async () => {
            const providers = await Provider.list()
            // Provider may or may not exist depending on where error occurred
            // Key is that it doesn't crash
            expect(providers).toBeDefined()
          },
        })
      },
    )
  })
})
