# Link-only migration — December 1, 2026

## Verified cutover

- Shared project: `dqxhcdxglrnakhzmzwvu` (Ishan's Projects).
- Original archive: 13,522 article rows / 12,321 distinct links, 64 publishers, 177 votes.
- `public.engblogs_article_links` retains all 12,321 distinct links in exactly the previous displayed order. Two duplicate URLs had conflicting historical titles/dates; the newest dated record is retained. Original rows remain in the private archive.
- Real collector runs added five previously skipped OpenAI links, giving 12,326 active links. First all-source scan: 47/47 sources, four inserts, 7.95 seconds. Immediate rerun: 47/47, zero inserts, 7.4 seconds.
- Active table: 4,956,160 bytes. Legacy tables still consume space while retained for rollback; no claim of reclaimed archive storage.
- rsrch production commit `5531ad2` reads the new table. Build/types passed; Vercel deployment succeeded; live page returned 200 with search and noindex. Existing 308 privacy redirect and support destination verified.
- `engblogs_legacy.engblogs_posts` and `engblogs_legacy.engblogs_upvotes` preserve all old records. Neither public table name exists anymore. No historical link is missing from the new index. The archive is unavailable to anonymous, authenticated and service API roles.
- No database functions or views referenced the old tables. The existing publisher foreign key is preserved on the new index. No active collector or reader uses the old tables. Legacy web UI/components remain recoverable through Git history.
- Security review found no new-table finding. Existing unrelated visitor-count function and Postgres-upgrade advisories are outside this change.

## Backup

Private verified gzip export on devbox:

`/home/ishan0102/.local/state/engblogs/backups/20261201T212309Z-link-migration.jsonl.gz`

Each JSON line contains `table` and `row`. All rows were read back after writing and table counts matched. File mode is private. Size: 1,898,609 bytes.

SHA256: `57de4e33709d7399c8832db0a11d5d48b93102727a43c452178fb2f826c4d656`

The adjacent `.manifest.json` records counts and hash. The earlier full-body export remains untouched. No table or project was permanently deleted.

## Separate archive project

`corpcplcbbbchszhzofk` is outside the connected Supabase account's permissions (`get_project` denied). It has not been inspected, paused or deleted. Before pausing it with the supported reversible pause action, use an authorized connection to inspect dependencies and export/verify any unique data. This is separate from the shared project's usage or any other organization's egress cutoff.
