-- Rollback for 20261231_pg_task_worker_retries.sql on civic_advocate
-- Note: DROP INDEX CONCURRENTLY cannot run inside a transaction block.

DROP INDEX CONCURRENTLY IF EXISTS public.idx_task_queue_pending_retries;

BEGIN;

ALTER TABLE public.task_queue
  DROP CONSTRAINT IF EXISTS chk_task_queue_attempts_nonneg;

ALTER TABLE public.task_queue
  DROP CONSTRAINT IF EXISTS chk_task_queue_max_retries_nonneg;

ALTER TABLE public.task_queue
  DROP COLUMN IF EXISTS attempts;

COMMIT;
