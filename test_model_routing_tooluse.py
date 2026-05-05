#!/usr/bin/env python3
"""
Model routing using Claude's native tool use API.

Instead of regex-based detection, Claude emits structured tool_use blocks
when it wants to execute a command. Detection is deterministic.

Flow:
1. Claude receives task with run_bash tool available
2. Claude emits tool_use block with command
3. Code executes command
4. Code sends tool_result back to Claude
5. Claude interprets results
"""

import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()

DATA_DIR = Path(__file__).parent / "data"
OUTPUT_DIR = DATA_DIR / "routing_tooluse"

# Model
CLAUDE_MODEL = "claude-sonnet-4-20250514"
CLAUDE_MAX_TOKENS = 1024

# Tool definition
TOOLS = [
    {
        "name": "run_bash",
        "description": "Execute a bash command in the local data directory. Use this when you need to run shell commands like ls, grep, find, cat, wc, etc.",
        "input_schema": {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                    "description": "The bash command to execute"
                }
            },
            "required": ["command"]
        }
    }
]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def execute_command(command: str) -> str:
    """Execute a shell command safely."""
    dangerous = ["rm -rf", "mkfs", "dd if=", "> /dev/", "chmod 777", "sudo"]
    if any(d in command.lower() for d in dangerous):
        return f"Refused to execute dangerous command: {command}"

    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=10,
            cwd=DATA_DIR
        )
        output = result.stdout.strip()
        if result.stderr.strip():
            output += f"\nStderr: {result.stderr.strip()}"
        if result.returncode != 0:
            output += f"\nExit code: {result.returncode}"
        return output if output else "(no output)"
    except subprocess.TimeoutExpired:
        return "Command timed out"
    except Exception as e:
        return f"Execution error: {e}"


def call_claude(messages: list[dict], tools: list[dict] | None = None) -> dict:
    """Call Claude API with optional tools. Returns full response."""
    client = anthropic.Anthropic()

    # Separate system message
    system_msg = None
    api_messages = []
    for m in messages:
        if m["role"] == "system":
            system_msg = m["content"]
        else:
            api_messages.append(m)

    request_params = {
        "model": CLAUDE_MODEL,
        "max_tokens": CLAUDE_MAX_TOKENS,
        "messages": api_messages,
    }
    if system_msg:
        request_params["system"] = system_msg
    if tools:
        request_params["tools"] = tools

    ts_sent = utc_now()
    response = client.messages.create(**request_params)
    ts_received = utc_now()

    return {
        "response": response,
        "timestamps": {"sent": ts_sent, "received": ts_received},
    }


def extract_text(response) -> str:
    """Extract text content from Claude response."""
    text = ""
    for block in response.content:
        if block.type == "text":
            text += block.text
    return text


def extract_tool_use(response) -> dict | None:
    """Extract tool_use block from Claude response if present."""
    for block in response.content:
        if block.type == "tool_use":
            return {
                "id": block.id,
                "name": block.name,
                "input": block.input,
            }
    return None


def save_run(run_data: dict):
    """Save run data to JSON file."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    filename = f"{timestamp}_routing_tooluse.json"
    outfile = OUTPUT_DIR / filename
    outfile.write_text(json.dumps(run_data, indent=2, default=str))
    print(f"\nSaved to: {outfile}")
    return outfile


def main():
    messages = []
    interactions = []

    run_metadata = {
        "started_at": utc_now(),
        "model": CLAUDE_MODEL,
        "detection": "native_tool_use",
        "work_dir": str(DATA_DIR),
    }

    # System prompt - no format instructions needed, tools handle it
    system_prompt = "You are a coding assistant. Use the run_bash tool when you need to execute shell commands."

    messages.append({"role": "system", "content": system_prompt})

    # --- Step 1: User task ---
    user_task = "List all JSON files in the current directory and show me how many there are."
    print(f"\n[1] User: {user_task}")
    print(f"    Model: {CLAUDE_MODEL}")

    messages.append({"role": "user", "content": user_task})

    # --- Step 2: Claude responds (may include tool_use) ---
    result = call_claude(messages, tools=TOOLS)
    response = result["response"]

    text = extract_text(response)
    tool_use = extract_tool_use(response)

    print(f"    Claude: {text[:200] if text else '(tool use only)'}")
    print(f"    Stop reason: {response.stop_reason}")

    # Build assistant message with all content blocks
    assistant_content = []
    for block in response.content:
        if block.type == "text":
            assistant_content.append({"type": "text", "text": block.text})
        elif block.type == "tool_use":
            assistant_content.append({
                "type": "tool_use",
                "id": block.id,
                "name": block.name,
                "input": block.input,
            })

    messages.append({"role": "assistant", "content": assistant_content})

    interactions.append({
        "step": "initial_response",
        "model": CLAUDE_MODEL,
        "text": text,
        "tool_use": tool_use,
        "stop_reason": response.stop_reason,
        "timestamps": result["timestamps"],
    })

    # --- Step 3: If tool use, execute and continue ---
    if tool_use and response.stop_reason == "tool_use":
        command = tool_use["input"].get("command", "")
        print(f"\n[2] Tool use detected: run_bash")
        print(f"    Command: {command}")

        # Execute
        print(f"\n[3] Executing command...")
        cmd_output = execute_command(command)
        print(f"    Output:\n{cmd_output}")

        interactions.append({
            "step": "tool_execution",
            "tool": "run_bash",
            "command": command,
            "output": cmd_output,
        })

        # Send tool result back
        messages.append({
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": tool_use["id"],
                    "content": cmd_output,
                }
            ],
        })

        # --- Step 4: Claude interprets results ---
        print(f"\n[4] Claude interpreting results...")
        result2 = call_claude(messages, tools=TOOLS)
        response2 = result2["response"]

        final_text = extract_text(response2)
        print(f"    Claude (final): {final_text}")

        # Add final response to messages
        final_content = []
        for block in response2.content:
            if block.type == "text":
                final_content.append({"type": "text", "text": block.text})

        messages.append({"role": "assistant", "content": final_content})

        interactions.append({
            "step": "final_response",
            "model": CLAUDE_MODEL,
            "text": final_text,
            "timestamps": result2["timestamps"],
        })

    else:
        print("    (No tool use - Claude answered directly)")

    # --- Save ---
    run_metadata["finished_at"] = utc_now()

    # Serialize messages for JSON (convert content blocks)
    serializable_messages = []
    for m in messages:
        if m["role"] == "system":
            serializable_messages.append(m)
        else:
            serializable_messages.append({
                "role": m["role"],
                "content": m["content"] if isinstance(m["content"], str) else m["content"],
            })

    run_data = {
        "metadata": run_metadata,
        "final_messages": serializable_messages,
        "interactions": interactions,
    }

    save_run(run_data)
    print("\nDone. Native tool use: Claude emits tool_use → Execute → Claude interprets")
    return 0


if __name__ == "__main__":
    exit(main())
