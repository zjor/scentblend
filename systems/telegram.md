# Telegram

The `telegram` server in [.mcp.json](../.mcp.json) runs [zjor/telegram-mcp](https://github.com/zjor/telegram-mcp) through [scripts/telegram-mcp.sh](../scripts/telegram-mcp.sh). It logs in as **your own Telegram account** (MTProto, not a bot). It can read chats, send messages and files, and download media. It cannot edit or delete anything.

Each person sets up their own credentials and session. Nothing secret goes into the repo.

## Setup

1. Install Go (1.25 or newer): `brew install go`.
2. Build the server:

   ```sh
   GOBIN=~/.local/bin go install github.com/zjor/telegram-mcp/cmd/telegram-mcp@latest
   ```

   The wrapper looks for the binary in `PATH`, then `~/.local/bin`, then `~/go/bin`. Set `TELEGRAM_MCP_BIN` to use another path.
3. At [my.telegram.org/apps](https://my.telegram.org/apps), create an app and copy `api_id` and `api_hash`.
4. Add to `.env.local` (git-ignored):

   ```sh
   TELEGRAM_API_ID=...
   TELEGRAM_API_HASH=...
   ```

5. Log in once, in a terminal: `scripts/telegram-mcp.sh login`. Scan the QR code in Telegram (Settings → Devices → Link Desktop Device). If you have a cloud password, it asks for it. Use `scripts/telegram-mcp.sh login --code` to log in with a phone number and code instead.
6. Restart Claude Code and approve the `telegram` server.

The session is saved to `~/.config/telegram-mcp/session.json`. It gives full access to your account, so treat it like a password. Without credentials or a session, the server fails to start. That only affects people who have not set it up.

## Tools

| Tool | What it does |
| --- | --- |
| `list_chats` | Chats, newest first (main or archive folder) |
| `read_chat` | Text history of one chat |
| `send_message` | Sends text to one chat, optionally scheduled |
| `send_file` | Sends a local file from an allowed folder |
| `get_user` | Profile of one user |
| `list_participants` | Members of a group |
| `download_media` | Saves a message attachment to a local file |

## Optional settings

Also read from `.env.local`:

| Variable | Default |
| --- | --- |
| `TELEGRAM_SESSION_PATH` | `~/.config/telegram-mcp/session.json` |
| `TELEGRAM_MCP_DOWNLOAD_DIR` | `downloads/` next to the session file |
| `TELEGRAM_MCP_SEND_DIRS` | Download folder only. Folders `send_file` may read from, separated by `:` |
| `TELEGRAM_MCP_MAX_DOWNLOAD_MB` / `TELEGRAM_MCP_MAX_UPLOAD_MB` | `100` |
| `TELEGRAM_MCP_DEBUG` | Set to `1` to log every Telegram call to stderr |

Do not run two Claude Code sessions with this server at the same time: the session files are not locked.

## Revoking access

Run `scripts/telegram-mcp.sh logout`, or end the session in Telegram → Settings → Devices.
