BEGIN;

DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'task_queue'
      AND column_name = 'attempts'
  ) THEN
    ALTER TABLE public.task_queue
      ADD COLUMN attempts integer NOT NULL DEFAULT 0;
  END IF;
END
$$;

-- Backfill attempts from existing retry_count without clobbering non-zero attempts
UPDATE public.task_queue
SET attempts = retry_count
WHERE retry_count > 0
  AND attempts = 0;

DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1
    FROM pg_constraint
    WHERE conname = 'chk_task_queue_attempts_nonneg'
      AND conrelid = 'public.task_queue'::regclass
  ) THEN
    ALTER TABLE public.task_queue
      ADD CONSTRAINT chk_task_queue_attempts_nonneg
      CHECK (attempts >= 0) NOT VALID;
  END IF;

  IF NOT EXISTS (
    SELECT 1
    FROM pg_constraint
    WHERE conname = 'chk_task_queue_max_retries_nonneg'
      AND conrelid = 'public.task_queue'::regclass
  ) THEN
    ALTER TABLE public.task_queue
      ADD CONSTRAINT chk_task_queue_max_retries_nonneg
      CHECK (max_retries >= 0) NOT VALID;
  END IF;
END
$$;

COMMIT;

ALTER TABLE public.task_queue
  VALIDATE CONSTRAINT chk_task_queue_attempts_nonneg;

ALTER TABLE public.task_queue
  VALIDATE CONSTRAINT chk_task_queue_max_retries_nonneg;

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_task_queue_pending_retries
  ON public.task_queue (id, attempts)
  WHERE status = 'pending'::task_status AND attempts < max_retries;
