#!/usr/bin/env python3
"""
Test client for OpenCode + remote Ollama setup.
Assumes: opencode serve running on localhost:4096
         with OLLAMA_HOST pointing to remote-host
"""

import requests
import json
import sys
from pathlib import Path
from datetime import datetime

BASE_URL = "http://localhost:4096"
OUTPUT_DIR = Path.home() / ".opencode-outputs"


def create_session() -> str:
    resp = requests.post(f"{BASE_URL}/session/")
    resp.raise_for_status()
    session = resp.json()
    print(f"Created session: {session['id']}")
    return session["id"]


def send_prompt(session_id: str, text: str, model: str = "llama3") -> dict:
    payload = {
        "parts": [{"type": "text", "text": text}],
        "model": {"providerID": "ollama", "modelID": model},
    }
    resp = requests.post(
        f"{BASE_URL}/session/{session_id}/message",
        json=payload,
        headers={"Content-Type": "application/json"},
    )
    resp.raise_for_status()
    return resp.json()


def get_messages(session_id: str) -> list:
    resp = requests.get(f"{BASE_URL}/session/{session_id}/message")
    resp.raise_for_status()
    return resp.json()


def save_session(session_id: str, messages: list):
    OUTPUT_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    outfile = OUTPUT_DIR / f"{timestamp}_{session_id[:8]}.json"
    with open(outfile, "w") as f:
        json.dump({"session_id": session_id, "messages": messages}, f, indent=2)
    print(f"Saved to: {outfile}")


def main():
    # Create session
    session_id = create_session()

    # Test prompt with default model
    print("\n--- Sending prompt (llama3) ---")
    result = send_prompt(session_id, "What is 2+2? Answer briefly.")
    print(f"Response: {json.dumps(result, indent=2)[:500]}...")

    # Switch model mid-conversation (if you have another model)
    # Uncomment to test model switching:
    # print("\n--- Sending follow-up (codellama) ---")
    # result = send_prompt(session_id, "Now explain why.", model="codellama")
    # print(f"Response: {json.dumps(result, indent=2)[:500]}...")

    # Retrieve full conversation
    print("\n--- Fetching all messages ---")
    messages = get_messages(session_id)
    print(f"Total messages: {len(messages)}")

    # Save locally
    save_session(session_id, messages)


if __name__ == "__main__":
    main()
