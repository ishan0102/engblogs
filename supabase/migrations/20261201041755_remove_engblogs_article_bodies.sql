SET lock_timeout = '5s';
-- Article bodies are transient; the collector now writes metadata and summaries only.
DROP INDEX IF EXISTS public.engblogs_search_index;
ALTER TABLE public.engblogs_posts DROP COLUMN full_text, DROP COLUMN description;
COMMENT ON TABLE public.engblogs_posts IS 'Engineering article index for rsrch.space/engblogs. Stores metadata, summaries and tags; never full article bodies.';
