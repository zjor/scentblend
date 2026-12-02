# Access

Who has access to which company system. People come from the [team list](README.md). Use this page when someone joins or leaves the team.

No passwords or tokens here. Credentials belong in the company's credential manager.

## Systems

| System | In scope | Access owner | How to request | Notes | Checked |
| --- | --- | --- | --- | --- | --- |
| GitHub repo [zjor/scentblend](https://github.com/zjor/scentblend) | Yes | Sergey | Ask Sergey | | 2026-12-02 |
| YouTrack [scentblend.youtrack.cloud](https://scentblend.youtrack.cloud) | Yes | Sergey (to confirm) | Ask Sergey | | |
| Google Drive [Scent Blend Disk](../../systems/google-drive.md) | Yes | Dasha (`scentblend.factory@gmail.com` owns the folder) | Ask Dasha | Shared read-only to team members | |
| Pipedrive ([CRM](../../systems/crm.md)) | Yes | To confirm | To confirm | | |
| Mail: `@scent-blend.com` mailboxes | Yes | To confirm | To confirm | Personal mailboxes in the domain, plus shared ones such as `cooperation@` | |
| Telegram team chats | Yes | To confirm | Ask a chat admin | | |
| Fakturoid | Yes | To confirm | To confirm | Find out how access was granted. The password probably needs rotation | |
| E-shop and Stripe | Yes | Аня | Ask Аня | Check with Аня if she shares access with anyone | |
| Raiffeisenbank | Yes | Аня | No access for others | Only Аня can log in | 2026-12-02 |

## Matrix

Levels: `admin`, `edit`, `read`, `—` (no access), `?` (not checked yet).

| Person | GitHub | YouTrack | Drive | Pipedrive | Mail | Telegram | Fakturoid | E-shop, Stripe | Bank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Аня | ? | ? | ? | ? | ? | ? | ? | admin | admin |
| Sergey Royz | admin (`zjor`) | ? | ? | ? | `sergey@` | ? | ? | ? | — |
| Darya Frolova | edit (`scentblendfactory-alt`) | ? | admin (owner) | ? | ? | ? | ? | ? | — |
| Mariya Abramyan | — | — | ? | ? | — | ? | ? | ? | — |
| Arina Manina | edit (`arinamanina`) | ? | ? | ? | ? | ? | ? | ? | — |
| Mariia Khvyts | — | ? | ? | ? | ? | ? | ? | ? | — |
| Maria Zamkina | — | ? | ? | ? | ? | ? | ? | ? | — |
| Edita | — | ? | ? | ? | ? | ? | ? | ? | — |
| Anastasia Titarenko | — | ? | ? | ? | ? | ? | ? | ? | — |
| Sofiya Polskikh | — | ? | ? | ? | ? | ? | ? | ? | — |
| Danil Chsherbakov | — | ? | ? | ? | ? | ? | ? | ? | — |
| Milana Popova | — | ? | ? | ? | ? | ? | ? | ? | — |

GitHub values come from the repo collaborator list (`gh api repos/zjor/scentblend/collaborators`, 2026-12-02).

## Offboarding

When someone leaves, remove their access in every system where their row is not `—`:

1. Disable their personal mailbox in the `@scent-blend.com` domain.
2. Remove them from the GitHub repo, YouTrack, Pipedrive and Telegram team chats.
3. Remove their Google Drive sharing.
4. Rotate any shared password they knew, for example Fakturoid.
5. Set their status to `Former` in the [team list](README.md), and set their row here to `—`.
