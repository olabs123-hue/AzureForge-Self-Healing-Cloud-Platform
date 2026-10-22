"""Controlled local fault injection. Explicit opt-in and service allowlist."""
import argparse
import subprocess
import time

p = argparse.ArgumentParser()
p.add_argument("action", choices=["stop-api", "restart-api"])
p.add_argument("--confirm-local", action="store_true", help="Required: modifies local Compose services")
a = p.parse_args()
if not a.confirm_local:
    p.error("pass --confirm-local to acknowledge service disruption")
cmd = ["docker", "compose", "stop" if a.action == "stop-api" else "restart", "api"]
print("Running:", " ".join(cmd))
subprocess.run(cmd, check=True)
