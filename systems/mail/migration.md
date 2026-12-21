# SOP: migrate a mailbox from Active24 to Google Workspace

- **Owner:** Sergey Royz (Head of IT)
- **Trigger:** a mailbox moves from Active24 to Google Workspace ([TM-31](https://scentblend.youtrack.cloud/issue/TM-31), [TM-33](https://scentblend.youtrack.cloud/issue/TM-33)), or new mail must be copied after the MX switch.
- **Last reviewed:** 2026-12-20
- **Decision:** [Google Workspace mail](../../company/decisions/2026-12-15-google-workspace-mail.md)

We copy mail with [imapsync](https://imapsync.lamiral.info/) from a Mac in Czechia. Google's Data Migration Service does not work for us: Active24 rejects IMAP logins from Google IP addresses (tested from Google Cloud Shell, see [TM-32](https://scentblend.youtrack.cloud/issue/TM-32)).

imapsync only copies. It never changes or deletes mail on Active24. You can run it again at any time: it copies only messages that are not in Gmail yet.

## Before you start

- The Workspace user exists (Admin console → Users). Gmail does not need to be activated: IMAP works before the MX switch, the web UI does not.
- `imapsync` is installed: `brew install imapsync`.

## Facts

| Item | Value |
| --- | --- |
| Source IMAP | `imap.m1.websupport.cz:993` (not `imap.active24.cz`, which rejects our logins) |
| Target IMAP | `imap.gmail.com:993` |
| Password files | `~/.config/imapsync/<name>.src` (Active24), `~/.config/imapsync/<name>.dst` (Gmail app password) |
| Gmail size limit over IMAP | 34 MB per message (`APPENDLIMIT=35651584`) |

## Steps

In the commands, `<name>` is the part before `@`, for example `darya`.

1. **Active24 password.** Get it, or reset it in the Active24 panel. Save it with `read`: it takes any character (`'`, `$`, spaces), adds no newline and keeps the password out of the shell history:

   ```sh
   mkdir -p ~/.config/imapsync && chmod 700 ~/.config/imapsync
   read -rs "P?Active24 password: " && printf '%s' "$P" > ~/.config/imapsync/<name>.src; unset P; echo
   wc -c < ~/.config/imapsync/<name>.src   # must equal the number of characters
   ```

   Paste the password from the password manager; do not type it. On a British keyboard layout Shift+3 gives `£`, not `#`. If the byte count is higher than the number of characters, the file has a non-ASCII character.

2. **Gmail app password.** An admin cannot create it for another user.
   1. Log in as `<name>@scent-blend.com` in a private browser window.
   2. Turn on 2-Step Verification: <https://myaccount.google.com/security>. Write down whose phone or app you used.
   3. Create an app password named `imapsync`: <https://myaccount.google.com/apppasswords>.
   4. Save it without the spaces Google shows:

      ```sh
      read -rs "P?Gmail app password: " && printf '%s' "${P// /}" > ~/.config/imapsync/<name>.dst; unset P; echo
      chmod 600 ~/.config/imapsync/<name>.*
      ```

   Google revokes all app passwords of a user when their account password changes (for example at first login). If imapsync worked before and now Gmail says `Invalid credentials`, create a new app password.

3. **Size check.** Logs in on both sides and counts messages; copies nothing:

   ```sh
   imapsync --host1 imap.m1.websupport.cz --ssl1 --user1 <name>@scent-blend.com --passfile1 ~/.config/imapsync/<name>.src \
            --host2 imap.gmail.com --ssl2 --user2 <name>@scent-blend.com --passfile2 ~/.config/imapsync/<name>.dst \
            --gmail2 --automap --justfoldersizes
   ```

   Check in the output:
   - `success login` on host1 and host2;
   - `Host1 Total size` — to plan the time (see "Duration");
   - `Host1 Biggest message` — if it is over 34 MB, see "Exceptions".

4. **Sync.** The same command without `--justfoldersizes`, plus `--syncinternaldates`. For a large mailbox, keep the Mac awake and plugged in:

   ```sh
   caffeinate -i imapsync --host1 imap.m1.websupport.cz --ssl1 --user1 <name>@scent-blend.com --passfile1 ~/.config/imapsync/<name>.src \
            --host2 imap.gmail.com --ssl2 --user2 <name>@scent-blend.com --passfile2 ~/.config/imapsync/<name>.dst \
            --gmail2 --automap --syncinternaldates
   ```

   `--gmail2 --automap` maps the folders: `Sent` → `[Gmail]/Sent Mail`, `Junk` → `[Gmail]/Spam`, `Trash` → `[Gmail]/Trash`.

5. **Second pass.** Run step 4 again. It must end with:
   - `Messages transferred : 0`
   - `Messages found in host1 not in host2 : 0 messages`
   - `Detected 0 errors`

6. **Record the result** in the migration issue: messages, size, errors, date.

## Expected result

- All messages from Active24 are in Gmail, in the mapped folders, with the original dates.
- The second pass copies nothing and finds no errors.

## Reading the numbers

- **`Messages found in host2 not in host1 : 2`** — Google's welcome emails. Normal.
- **`Messages found duplicate on host1 : N`** — the same message (same Message-ID) is stored twice on Active24. Gmail keeps one copy. So Gmail can have fewer messages than Active24. That is fine when `host1 not in host2` is 0.
- **`[OVERQUOTA] Account exceeded command or bandwidth limits`** and exit code 113 — Gmail limited the upload. imapsync reconnects and goes on. Run the second pass; if it still copies messages, wait a few hours and run it again.

## Duration

Measured on 2026-12-20:

| Mailbox | Messages | Size | Time |
| --- | --- | --- | --- |
| `sergey@` | 17 | 0.3 MB | 22 s |
| `darya@` | 13 | 0.2 MB | under 1 min |
| `arina@` | 8 | 0.1 MB | under 1 min |
| `cooperation@` | 5,654 | 16.7 GB | 2 h 38 min, 40 `OVERQUOTA` errors, all retried |

## Exceptions

- **Message over 34 MB.** imapsync skips it. Download the `.eml`, save it and its attachments to the shared drive folder `Mail archive/<mailbox>/<date>-<subject>/`, and upload a copy without attachments, with a link to the folder, to Gmail. See TM-33, step 7. None found so far: the largest in `cooperation@` is 30.6 MB.
- **Login fails on Active24 (`AUTHENTICATIONFAILED`).** Check the host (`imap.m1.websupport.cz`) and the password file: no newline, no non-ASCII character (see step 1). Check the file before each new attempt; do not retry more than 2–3 times, the account can get locked.
- **Login fails on Gmail (`Invalid credentials`).** Check that 2-Step Verification is on and the app password has no spaces. If it worked before, the user's password was changed and the app password was revoked: create a new one.

## MX switch

Done for `scent-blend.com` on 2026-12-20. DNS is in our Cloudflare account; changes go through the API with the token in `~/.config/cloudflare/scentblend.env` (Zone DNS Edit, `scent-blend.com` only).

Before the switch, every address that receives mail must exist in Workspace as a user or an alias. Mail to a missing address bounces. Mailboxes can be migrated after the switch, as long as the Workspace user exists and the Active24 mailbox is not deleted.

1. Back up the zone: `GET /zones/<zone>/dns_records`, save the JSON.
2. Add `MX 1 smtp.google.com`. Then delete the Active24 MX records (`mx10`/`mx20.active24.cz`). In this order there is no moment without MX.
3. SPF: add `include:_spf.google.com`. Keep `include:_spf.websupport.cz` while any mailbox still sends from Active24. Keep exactly one `v=spf1` record.
4. Do not touch `send.scent-blend.com` (Resend) or the Active24 host records (`imap`, `smtp`, …): imapsync still needs them.
5. Admin console → Apps → Google Workspace → Gmail → **Activate Gmail**.
6. DKIM: Admin console → Apps → Gmail → Authenticate email → Generate new record. Add it as TXT `google._domainkey`, then click **Start authentication**. Until then DMARC passes through SPF.
7. Check with `dig MX scent-blend.com @8.8.8.8` and by sending a test email to an outside address ("Show original": SPF and DKIM `PASS`).

## After the MX switch

Run step 4 once more for every mailbox. It copies mail that arrived on Active24 while DNS was changing. Repeat after a day. Then Active24 stays read-only until it is cancelled (TM-33, step 10).

Remove `include:_spf.websupport.cz` from SPF when no mailbox sends from Active24 anymore.
