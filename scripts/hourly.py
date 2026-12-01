"""Bounded, single-owner RSS ingestion; run on the devbox with systemd."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
import fcntl
import json
import os
from pathlib import Path
import sys
import tempfile
import time

from dotenv import dotenv_values
from supabase import create_client

from sources import active_sources, read_source



def config():
    values = dict(dotenv_values(Path(__file__).with_name('.env')))
    values.update({key: os.environ[key] for key in ('SUPABASE_URL', 'SUPABASE_KEY') if key in os.environ})
    for key in ('SUPABASE_URL', 'SUPABASE_KEY'):
        if not values.get(key):
            raise ValueError(f'Missing {key}')
    return values


def existing_links(db, candidates):
    # Check only links present in this run's feeds, not the entire growing archive.
    links = sorted(candidates)
    known = set()
    for start in range(0, len(links), 100):
        rows = db.table('engblogs_article_links').select('link').in_('link', links[start:start + 100]).execute().data
        known.update(row['link'] for row in rows)
    return known


def ingest(args, stats):
    settings = config()
    db = create_client(settings['SUPABASE_URL'], settings['SUPABASE_KEY'])
    feeds = active_sources()
    if args.source:
        feeds = [feed for feed in feeds if feed['company'] in args.source]
        if len(feeds) != len(set(args.source)):
            raise ValueError('Unknown or inactive source')
    stats['feeds'] = len(feeds)
    candidates = {}
    cutoff = (datetime.now(timezone.utc).date() - timedelta(days=args.lookback_days)).isoformat()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        jobs = {pool.submit(read_source, feed): feed['company'] for feed in feeds}
        for job in as_completed(jobs):
            company = jobs[job]
            try:
                rows, invalid = job.result()
                stats['invalid_entries'] += invalid
                stats['feeds_ok'] += 1
                for row in rows:
                    if row['published_at'] >= cutoff:
                        # Shared articles may appear in several feeds. Resolve them
                        # consistently regardless of which request finishes first.
                        previous = candidates.get(row['link'])
                        if previous is None or (row['published_at'], row['company']) > (previous['published_at'], previous['company']):
                            candidates[row['link']] = row
            except Exception as error:
                stats['feed_errors'].append({'company': company, 'error': type(error).__name__, 'http_status': getattr(getattr(error, 'response', None), 'status_code', None)})
                print(f'Feed warning: {company}: {type(error).__name__}', flush=True)
    if not stats['feeds_ok']:
        raise RuntimeError('All feeds failed')
    known = existing_links(db, candidates)
    pending = sorted((row for link, row in candidates.items() if link not in known),
                     key=lambda row: (row['published_at'], row['link']), reverse=True)
    stats.update(existing=len(known), pending=len(pending))
    print(f"Feeds {stats['feeds_ok']}/{len(feeds)}; existing {len(known)}; unseen {len(pending)}", flush=True)
    selected = pending[:args.max_new]
    for start in range(0, len(selected), 100):
        batch = [{key: row[key] for key in ('title', 'link', 'company', 'published_at')}
                 for row in selected[start:start + 100]]
        # The unique link constraint also protects against overlapping/manual runs.
        result = db.table('engblogs_article_links').upsert(batch, on_conflict='link', ignore_duplicates=True).execute()
        stats['inserted'] += len(result.data)
    stats['remaining'] = len(pending) - stats['inserted']


def write_status(path, stats):
    with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, delete=False) as file:
        json.dump(stats, file, indent=2)
        temporary = file.name
    os.replace(temporary, path)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--max-new', type=int, default=200)
    parser.add_argument('--workers', type=int, default=8)
    parser.add_argument('--source', action='append', help='Restrict a bounded verification run to an active source; repeatable')
    parser.add_argument('--lookback-days', type=int, default=120, help='Only import recent articles; existing history is retained')
    parser.add_argument('--state-dir', type=Path, default=Path('~/.local/state/engblogs').expanduser())
    args = parser.parse_args(argv)
    if not 1 <= args.lookback_days <= 3650:
        parser.error('Require lookback-days 1–3650')
    if not 1 <= args.workers <= 8 or not 1 <= args.max_new <= 1000:
        parser.error('Require workers 1–8 and max-new 1–1000')
    args.state_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (args.state_dir / 'ingest.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print('Another importer owns the lock', file=sys.stderr)
            return 1
        started = time.monotonic()
        stats = dict(started_at=datetime.now(timezone.utc).isoformat(), status='running',
                     inserted=0, feeds_ok=0, invalid_entries=0, feed_errors=[])
        write_status(args.state_dir / 'last-run.json', stats)
        try:
            ingest(args, stats)
            stats['status'] = 'degraded' if stats['feed_errors'] else 'success'
        except Exception as error:
            # SDK exception strings can contain credential fragments. Log only the class/code.
            stats.update(status='failed', error=type(error).__name__, http_status=getattr(error, 'status_code', None))
        stats.update(finished_at=datetime.now(timezone.utc).isoformat(), seconds=round(time.monotonic()-started, 2))
        write_status(args.state_dir / 'last-run.json', stats)
        if stats['status'] != 'failed':
            write_status(args.state_dir / 'last-success.json', stats)
        print(json.dumps(stats), flush=True)
        return int(stats['status'] == 'failed')


if __name__ == '__main__':
    raise SystemExit(main())
