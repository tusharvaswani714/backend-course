-- session 1
SELECT xmin, xmax, ctid, id, balance FROM accounts WHERE id = 1;

-- session 2
SELECT xmin, xmax, ctid, id, balance FROM accounts WHERE id = 1;

-- session 1
BEGIN;

-- session 1
SELECT pg_current_xact_id();

-- session 1
UPDATE accounts SET balance = balance + 10 WHERE id = 1;

-- session 1
SELECT xmin, xmax, ctid, id, balance FROM accounts WHERE id = 1;

-- session 2
SELECT xmin, xmax, ctid, id, balance FROM accounts WHERE id = 1;

-- session 1
COMMIT;

-- session 2
SELECT xmin, xmax, ctid, id, balance FROM accounts WHERE id = 1;
