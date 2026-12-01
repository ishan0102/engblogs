-- Reversible retirement after verified exports, link parity and production cutover.
-- No tables or article links are dropped. This schema is not exposed by PostgREST.
CREATE SCHEMA engblogs_legacy;
REVOKE ALL ON SCHEMA engblogs_legacy FROM PUBLIC, anon, authenticated, service_role;
DO $$
BEGIN
    IF EXISTS (SELECT link FROM public.engblogs_posts
               EXCEPT SELECT link FROM public.engblogs_article_links)
    THEN RAISE EXCEPTION 'Cannot archive: missing historical links'; END IF;
END $$;
ALTER TABLE public.engblogs_posts SET SCHEMA engblogs_legacy;
ALTER TABLE public.engblogs_upvotes SET SCHEMA engblogs_legacy;
REVOKE ALL ON ALL TABLES IN SCHEMA engblogs_legacy FROM PUBLIC, anon, authenticated, service_role;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA engblogs_legacy FROM PUBLIC, anon, authenticated, service_role;
DROP POLICY engblogs_read_posts ON engblogs_legacy.engblogs_posts;
COMMENT ON SCHEMA engblogs_legacy IS
    'Private reversible archive of obsolete Engblogs posts and votes, exported and retired December 2026. No runtime uses this schema.';
