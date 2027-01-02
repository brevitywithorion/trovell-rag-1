"""The stale-claim sweep fails and releases jobs all or nothing (#99)."""

from __future__ import annotations

import sqlite3

import pytest

from trovell.job_store import JobStore


def _two_stale_jobs(tmp_path) -> JobStore:
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    payload = {"file_bytes_b64": "AAA", "filename": "a.pdf", "mime": "application/pdf"}
    for job_id in ("exhausted", "retry"):
        store.enqueue(job_id, "doc-" + job_id, payload)
        assert store.claim_next("worker-1") is not None
    store._conn.execute(
        "UPDATE jobs SET claimed_at = 1, attempts = 3 WHERE job_id = 'exhausted'"
    )
    store._conn.execute(
        "UPDATE jobs SET claimed_at = 1, attempts = 1 WHERE job_id = 'retry'"
    )
    return store


def _rows(store: JobStore):
    return [dict(r) for r in store._conn.execute("SELECT * FROM jobs ORDER BY job_id")]


def test_failure_between_sweep_updates_rolls_back_both(tmp_path):
    store = _two_stale_jobs(tmp_path)
    before = _rows(store)
    store._conn.execute(
        "CREATE TRIGGER fail_release BEFORE UPDATE ON jobs "
        "WHEN NEW.status = 'pending' "
        "BEGIN SELECT RAISE(ABORT, 'injected sweep failure'); END"
    )

    with pytest.raises(sqlite3.IntegrityError, match="injected sweep failure"):
        store.release_stale_claims(stale_seconds=60, max_attempts=3)

    assert _rows(store) == before
    assert not store._conn.in_transaction

    store._conn.execute("DROP TRIGGER fail_release")
    assert store.release_stale_claims(stale_seconds=60, max_attempts=3) == 1
    assert store.get("exhausted")["status"] == "failed"
    assert store.get("retry")["status"] == "pending"


@pytest.mark.parametrize("max_attempts", [0, 3])
def test_sweep_without_stale_jobs_ends_its_transaction(tmp_path, max_attempts):
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    assert store.release_stale_claims(stale_seconds=60, max_attempts=max_attempts) == 0
    assert not store._conn.in_transaction
    assert store.release_stale_claims(stale_seconds=0, max_attempts=max_attempts) == 0
    assert not store._conn.in_transaction
