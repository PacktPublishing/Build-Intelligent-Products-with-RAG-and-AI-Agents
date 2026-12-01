-- Read-only catalog check after running the COMPLETE initial migration.
-- Expect exactly two rows, both with rls_enabled and allowance_function_exists true.
-- This confirms metadata, not effective ownership policies; also run the two-account check.
select c.relname as table_name,
       c.relrowsecurity as rls_enabled,
       to_regprocedure('public.consume_daily_request()') is not null
           as allowance_function_exists
from pg_catalog.pg_class c
join pg_catalog.pg_namespace n on n.oid = c.relnamespace
where n.nspname = 'public'
  and c.relkind = 'r'
  and c.relname in ('daily_usage', 'roasts')
order by c.relname;
