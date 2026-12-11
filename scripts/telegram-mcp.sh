#!/bin/sh
# Runs the Telegram user-account MCP server (zjor/telegram-mcp). With no
# arguments it starts "serve" on stdio, for .mcp.json. Any arguments are passed
# through, so "scripts/telegram-mcp.sh login" logs in with the same credentials.
#
# Reads TELEGRAM_* settings from the environment or from .env.local in the
# project root. The env file is parsed, never sourced, and values reach the
# server through its environment, never its arguments. See systems/telegram.md.
set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
project_dir=$(dirname "$script_dir")

if [ "$#" -eq 0 ]; then
    set -- serve
fi

TELEGRAM_ENV_FILE="$project_dir/.env.local" exec python3 -I -c '
import os
import shutil
import sys

env = dict(os.environ)
path = env.pop("TELEGRAM_ENV_FILE")
if os.path.isfile(path):
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            if line.startswith("export "):
                line = line[len("export "):]
            key, val = line.split("=", 1)
            key, val = key.strip(), val.strip()
            if not key.startswith("TELEGRAM_") or env.get(key):
                continue
            if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"\x27":
                val = val[1:-1]
            env[key] = val

missing = [k for k in ("TELEGRAM_API_ID", "TELEGRAM_API_HASH") if not env.get(k)]
if missing:
    sys.exit("telegram-mcp: not set (environment or .env.local): " + ", ".join(missing))

binary = env.get("TELEGRAM_MCP_BIN") or shutil.which("telegram-mcp")
if not binary:
    for candidate in ("~/.local/bin/telegram-mcp", "~/go/bin/telegram-mcp"):
        candidate = os.path.expanduser(candidate)
        if os.access(candidate, os.X_OK):
            binary = candidate
            break
if not binary:
    sys.exit("telegram-mcp: binary not found; see systems/telegram.md to install it")

os.execve(binary, [binary] + sys.argv[1:], env)
' "$@"
