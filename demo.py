"""Start the API and dashboard. Use --local for Qwen."""

import argparse
import json
import os
import subprocess
import sys
import time
import secrets
from urllib.request import Request, urlopen

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--local", action="store_true", help="Use Qwen via Ollama")
args = parser.parse_args()
mode = "offline"
if args.local:
    from qualification import check_local_model

    check_local_model()
    mode = "ollama-v1"

env = dict(
    os.environ,
    PILOT_LOCAL_DEMO="1",
    PILOT_API_TOKEN=secrets.token_urlsafe(32),
    PILOT_PROMPT=mode,
    DEMO="1",
    PILOT_URL="http://127.0.0.1:8000",
    DATABASE_URL="sqlite:///qwen.db" if args.local else "sqlite:///pilot.db",
)


def start(*args):
    return subprocess.Popen([sys.executable, "-m", *args], env=env)


children = []
try:
    server = start(
        "uvicorn", "api:app", "--host", "127.0.0.1", "--port", "8000", "--no-access-log"
    )
    children.append(server)
    for _ in range(120):
        if server.poll() is not None:
            raise SystemExit("API failed to start")
        try:
            with urlopen(Request(env["PILOT_URL"] + "/health", headers={"Authorization": "Bearer " + env["PILOT_API_TOKEN"]}), timeout=1) as r:
                if json.load(r)["mode"] == mode:
                    break
                raise SystemExit("Stop the other API on port 8000 first.")
        except OSError:
            time.sleep(0.25)
    else:
        raise SystemExit("API startup timeout")
    children.append(start("streamlit", "run", "dashboard.py", "--server.port=8501", "--server.address=127.0.0.1"))
    while all(child.poll() is None for child in children):
        time.sleep(1)
except KeyboardInterrupt:
    pass
finally:
    for child in children:
        if child.poll() is None:
            child.terminate()
    for child in children:
        child.wait()
