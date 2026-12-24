# Mail

Company mail runs in two domains: `scent-blend.com` and `scentblend.cz`. Personal mailboxes use `name@scent-blend.com`. Shared mailboxes are listed below.

The move from Active24 to Google Workspace is in progress: see the [mailbox migration SOP](migration.md).

Agents work with mailboxes through the `mail-*` MCP servers in `.mcp.json`. These servers never send mail: they create drafts, and a human reviews and sends them from a mail client. To connect a mailbox, follow the [MCP setup SOP](mcp-setup.md).

## Shared mailboxes

| Address | Purpose | MCP server |
| --- | --- | --- |
| `cooperation@scent-blend.com` | Communication with customers | `mail-cooperation` |
| `production@scent-blend.com` | Communication with suppliers | `mail-production` |
| `cooperation@scentblend.cz` | Public business email on the Czech website. Purpose to confirm | None |

Who uses a shared mailbox is in the **Shared mailbox** field of their [team profile](../../company/team/README.md). The operator's profile sets their default mailbox.

`cooperation@scent-blend.com` and `cooperation@scentblend.cz` are two separate mailboxes, not aliases.

Pick the mailbox by who the email is for: customers go through `cooperation@scent-blend.com`, suppliers through `production@scent-blend.com`.

The personal mailbox `sergey@scent-blend.com` is available through `mail-personal`.

## What agents can do

- Create drafts: new messages, replies, reply-all, forwards (`create_draft`).
- Change their own drafts (`update_draft`) and delete them (`delete_draft`). Drafts saved by a mail client cannot be changed or deleted.
- Attach files: `create_draft` returns an `upload_url`. POST each file to it as `multipart/form-data` with the field `file`:

  ```sh
  curl -s -X POST -F "file=@$HOME/Downloads/<file>" "<upload_url>"
  ```

## Language

Reply in the language of the incoming email. Write new emails in Czech.

## Formatting

Every draft gets an HTML body (`body_html`) in **Verdana 10pt**, plus a plain-text `body_text` with the same content:

```html
<div style="font-family: Verdana, sans-serif; font-size: 10pt;">
  <p>Dobrý den,</p>
  <p>...</p>
</div>
```

Use `<p>` for paragraphs and `<br>` for line breaks inside one block (e.g. a signature). Do not set other fonts or sizes.
