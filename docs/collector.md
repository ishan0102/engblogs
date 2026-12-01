# Running the collector

Use Python 3.13 and uv. Set `SUPABASE_URL` and the server-side `SUPABASE_KEY` in the process environment or `scripts/.env`. No OpenAI key is used. Never expose the server key in the website.

```sh
cd scripts
uv sync --frozen
uv run hourly.py --source OpenAI --max-new 1
uv run sources.py
```

The collector reads the reviewed source catalog, fetches at most eight feeds/listings concurrently, checks only those candidate links against the database, and inserts up to 200 new links per run. It stores title, link, publication date and company. Publisher article bodies, summaries and tags are not extracted or stored. The unique link constraint and filesystem lock prevent duplicates. There are no per-article HTTP or model calls.

Default lookback is 120 days; `--lookback-days` accepts 1–3650. `--max-new` accepts 1–1000. `--source` can be repeated. Dates must come from publishers. All-feed failure or a database error fails the run; partial source failures report degraded coverage. Status and elapsed time live in `~/.local/state/engblogs/last-run.json`; `last-success.json` retains the last completed scan. Logs go to the journal.

## Devbox

Deploy a release under `~/.local/share/engblogs/releases`, install locked dependencies with `uv sync --frozen --project scripts`, and point `~/.local/share/engblogs/app` at it. Credentials live in `~/.config/engblogs/importer.env` with mode 0600. Install the user units:

```sh
cp deploy/engblogs.service deploy/engblogs.timer ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user start engblogs.service
systemctl --user enable --now engblogs.timer
```

User lingering keeps the timer running after logout. Keep the old Mac importer disabled. Feeds run hourly; rsrch caches the browsing index for six hours. Source configuration is in `sources.json`; rsrch's browsing catalog is `client/lib/engblogs-sources.json`. `uv run sources.py --sync` audits the active sources, backs up the publisher catalog and upserts metadata.

## Storage and rollback

`public.engblogs_article_links` is the active article index. `public.engblogs_links` is the existing publisher catalog (not article links). Public access is read-only; writes use the server credential.

The December 2026 migration chooses the newest dated occurrence of each historical link, preserving the existing distinct-link order. The old article and vote tables are retained privately after the reader and collector switch, and a gzip export is retained on the devbox. No unique article link is removed. See [migration verification](migration.md) for backup and parity details.

To roll back, pause the timer, restore the legacy tables to `public` and their original grants, repoint the collector release and rsrch reader, then resume the timer. Copy any links collected since migration into the legacy posts table first. Historical migrations retain the original schema and grants; do not run the pre-migration collector while its tables are private.

## Old domain

`client/vercel.json` serves static permanent redirects to rsrch, including privacy and support URLs. The obsolete Next.js UI is removed; its code remains in Git history. Keep redirects until engblogs.dev expires on July 5, 2027; auto-renew is off. No change to the separate Engblogs Archive Supabase project is part of this migration.
