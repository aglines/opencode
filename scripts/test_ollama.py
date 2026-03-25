#!/usr/bin/env python3
"""Batch test: run prompts from file, switch models mid-run."""

import json
import requests
from datetime import datetime
from pathlib import Path

OLLAMA_HOST = "http://{env:TAILSCALE_IP}:11434"
MODEL_1 = "qwen3:8b"
MODEL_2 = "qwen3:1.7b"
DATA_DIR = Path(__file__).parent / "data"
PROMPTS_FILE = DATA_DIR / "testdata1.txt"

# Switch model after this many prompts
SWITCH_AFTER = 2


def chat(messages: list, model: str, temperature: float = 0.7) -> tuple[str, float]:
    """Send messages to Ollama, return (response, temperature used)."""
    url = f"{OLLAMA_HOST}/api/chat"
    api_messages = [{"role": m["role"], "content": m["content"]} for m in messages]
    payload = {
        "model": model,
        "messages": api_messages,
        "stream": False,
        "options": {"temperature": temperature},
    }
    resp = requests.post(url, json=payload, timeout=120)
    resp.raise_for_status()
    return resp.json()["message"]["content"], temperature


def run_batch(prompts: list[str], run_number: int) -> list[dict]:
    """Run a batch of prompts, switching model after SWITCH_AFTER."""
    messages = []

    for i, prompt in enumerate(prompts):
        # Switch model after SWITCH_AFTER prompts
        model = MODEL_1 if i < SWITCH_AFTER else MODEL_2
        temp = 0.3 if i < SWITCH_AFTER else 0.9

        print(f"[Run {run_number}] User: {prompt}")
        messages.append({"role": "user", "content": prompt})

        response, temp_used = chat(messages, model, temp)
        print(f"[Run {run_number}] Assistant ({model}, temp={temp_used}): {response}\n")
        messages.append({
            "role": "assistant",
            "content": response,
            "model": model,
            "temperature": temp_used
        })

    return messages


def main():
    # Load prompts
    prompts = [p.strip() for p in PROMPTS_FILE.read_text().splitlines() if p.strip()]
    print(f"Loaded {len(prompts)} prompts from {PROMPTS_FILE}\n")

    DATA_DIR.mkdir(exist_ok=True)

    # Run twice
    for run_num in range(1, 3):
        print(f"{'='*50}")
        print(f"RUN {run_num}")
        print(f"{'='*50}\n")

        messages = run_batch(prompts, run_num)

        # Save this run
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        outfile = DATA_DIR / f"{timestamp}_run{run_num}.json"
        outfile.write_text(json.dumps({"run": run_num, "messages": messages}, indent=2))
        print(f"Saved to: {outfile}\n")


if __name__ == "__main__":
    main()
