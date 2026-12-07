-- 003: when a run's snapshots were all frozen. Such a run can be resumed after a crash or restart (QR-05).

ALTER TABLE runs ADD COLUMN collected_at TIMESTAMPTZ NULL;
