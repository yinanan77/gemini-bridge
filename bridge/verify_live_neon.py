"""Check one fresh, model-pinned Antigravity response; keep auth output private."""
import json
import os
import secrets
import subprocess
import sys

MODEL = "gemini-4-neon-high"
nonce = secrets.token_hex(12)
prompt = f"Return exactly this token, with no formatting: {nonce}"
command = ["agy", "-p", prompt, "--model", MODEL, "--output-format", "stream-json"]
if any(os.environ.get(k) for k in ("GEMINI_API_KEY", "AGY_ADC_AUTH", "GOOGLE_APPLICATION_CREDENTIALS")):
    sys.exit("This test requires the owner's personal OAuth profile.")
try:
    result = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True,
                            text=True, timeout=100)
except subprocess.TimeoutExpired:
    sys.exit("CLI timed out; no verified receipt.")
if result.returncode:
    diagnostic = (result.stderr + result.stdout).lower()
    if any(word in diagnostic for word in ("authentication", "sign in", "login", "oauth")):
        sys.exit("Personal Google authorization required on this runner.")
    sys.exit(f"CLI exited {result.returncode}; no verified receipt.")
events = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
starts = [item for item in events if item.get("event") == "init"]
ends = [item["result"] for item in events if item.get("event") == "result"]
if len(starts) != 1 or len(ends) != 1:
    sys.exit("Missing unique startup and final events.")
start, end = starts[0], ends[0]
if not (start["init"].get("model") == MODEL and start.get("conversation_id")
        and start["conversation_id"] == end.get("conversation_id")
        and end.get("status") == "SUCCESS" and end.get("response", "").strip() == nonce):
    sys.exit("Receipt mismatch.")
print(json.dumps({"model": MODEL, "status": "verified", "conversation_id": end["conversation_id"]}))
