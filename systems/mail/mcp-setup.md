# SOP: connect a Gmail mailbox to an agent (mail MCP)

- **Owner:** Sergey Royz (Head of IT)
- **Trigger:** a person or agent needs to read a mailbox and write drafts from Claude Code, or a mailbox moved to Google Workspace and its MCP connection stopped working.
- **Last reviewed:** 2026-12-24

Agents reach mailboxes through our IMAP MCP server at `https://imap.scentblend.royz.cc/mcp`. The server logs in to Gmail over IMAP with the mailbox's address and a Gmail **app password**. It only reads mail and writes drafts; it never sends. See the [mail README](README.md) for what agents can do.

## Account password and app password

A Google account can have two kinds of passwords.

| | Account password | App password |
| --- | --- | --- |
| What it is | The password you type at `accounts.google.com` | A 16-letter password that Google generates for one program |
| Used for | Logging in to Gmail in a browser or the Gmail app | Programs that log in over IMAP/SMTP: our MCP server, imapsync, Thunderbird |
| 2-Step Verification | Asks for a second step (phone, app) | No second step. The password alone is enough |
| Scope | The whole Google account | Mail access by the program that uses it |
| How to stop it | Change the account password | Delete only this app password; the account and other app passwords keep working |

IMAP programs cannot answer a 2-Step Verification prompt, so Google rejects the account password over IMAP. Use an app password instead.

Rules:

- **2-Step Verification must be on.** Google does not show the app password page without it.
- **Only the mailbox owner can create it.** A Workspace admin cannot create an app password for another user. For a shared mailbox (`cooperation@`, `production@`), log in as that mailbox.
- **Google shows it once.** Save it right away. If you lose it, delete it and create a new one.
- **Changing the account password deletes all app passwords** of that account. After a password change (also the forced change at first login), create a new one.
- **One app password per program and per machine.** Name it so you know where it is used, for example `mcp-sergey-macbook`. Then you can delete one without breaking the others.

## Steps

### 1. Turn on 2-Step Verification

1. Open a private browser window and log in as the mailbox, for example `cooperation@scent-blend.com`.
2. Go to <https://myaccount.google.com/security> → **2-Step Verification** → turn it on.
3. For a shared mailbox, write down whose phone or authenticator app you used, in the mailbox owner's [team profile](../../company/team/README.md) or in the task. Without it, nobody can log in to the mailbox later.

### 2. Create the app password

1. Go to <https://myaccount.google.com/apppasswords> (in the same window).
2. Enter a name, for example `mcp-<your-name>-<machine>`, and click **Create**.
3. Google shows a 16-letter password in four groups, like `abcd efgh ijkl mnop`. Copy it. Spaces do not matter to Gmail, but save it without them.
4. Save it in your password manager, under the mailbox address.

If the page says "The setting you are looking for is not available for your account", 2-Step Verification is off (go back to step 1) or the Workspace admin blocked app passwords. Ask Sergey Royz.

### 3. Get the MCP token

Ask Sergey Royz for `IMAP_MCP_TOKEN`. Everyone gets the token from him; it is not stored in the repo or a shared drive. Also ask him if your mailbox needs `IMAP_HOST`.

### 4. Write the env file

Each mailbox has its own env file in the repo root. Git ignores `.env.local` and `.env.*.local`, so they never reach the repo.

| Mailbox | Env file | MCP server |
| --- | --- | --- |
| Your personal mailbox | `.env.local` | `mail-personal` |
| `cooperation@scent-blend.com` | `.env.cooperation.local` | `mail-cooperation` |
| `production@scent-blend.com` | `.env.production.local` | `mail-production` |

The file contains:

```sh
IMAP_MCP_TOKEN=<token from Sergey>
IMAP_USER=cooperation@scent-blend.com
IMAP_PASSWORD=<app password, no spaces>
# IMAP_HOST=imap.gmail.com   # only if Sergey says so
```

Then make it readable only by you:

```sh
chmod 600 .env.cooperation.local
```

Do not paste the app password or the token into a chat, a task or an agent prompt. Do not let an agent read these files.

### 5. Where the app password goes

You do not give the app password to the agent. The path is:

1. Claude Code starts the MCP server entry from [.mcp.json](../../.mcp.json).
2. The entry runs [scripts/imap-mcp-headers.sh](../../scripts/imap-mcp-headers.sh) with the env file of that mailbox.
3. The script sends the token, the address and the app password as HTTP headers (`Authorization`, `X-IMAP-Username`, `X-IMAP-Password`) to the MCP server.
4. The MCP server logs in to Gmail over IMAP with them.

The script needs `jq` (`brew install jq`).

### 6. Add a new mailbox (only if it is not in the table above)

Add an entry to [.mcp.json](../../.mcp.json) with its own env file, then add a row to the table in step 4 and to the [mail README](README.md):

```json
"mail-<name>": {
  "type": "http",
  "url": "https://imap.scentblend.royz.cc/mcp",
  "headersHelper": "IMAP_MCP_ENV_FILE=./.env.<name>.local ./scripts/imap-mcp-headers.sh"
}
```

### 7. Check

1. Check that the script builds the headers without errors. It prints the secrets, so send the output to `jq keys` only:

   ```sh
   IMAP_MCP_ENV_FILE=./.env.cooperation.local ./scripts/imap-mcp-headers.sh | jq keys
   ```

   You should see `Authorization`, `X-IMAP-Password`, `X-IMAP-Username`.

2. Restart Claude Code in the repo. Run `/mcp` and check that the server (for example `mail-cooperation`) is connected.
3. Ask the agent to list the mailbox folders. A list with `INBOX` means it works.

## Problems

- **`imap-mcp-headers: IMAP_PASSWORD is not set`** — the env file is missing, has a different name, or the variable name is wrong. Check the table in step 4.
- **`Invalid credentials` / `AUTHENTICATIONFAILED`** — the app password is wrong, has spaces, or was deleted. If it worked before, the account password was changed and Google deleted all app passwords: create a new one (step 2).
- **The MCP server rejects the request (not an IMAP error)** — the token is wrong or expired. Ask Sergey Royz.
- **IMAP is blocked** — the Workspace admin turned off IMAP for the user (Admin console → Apps → Google Workspace → Gmail → End user access → POP and IMAP access). Ask Sergey Royz.
- **You lost the app password** — delete it at <https://myaccount.google.com/apppasswords> and create a new one. Google never shows an old one again.
