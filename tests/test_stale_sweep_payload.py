"""
tests/test_stale_sweep_payload.py

A job the stale-claim sweep fails loses its payload, like a job failed
by the normal path (#77).
"""

from __future__ import annotations

from trovell.job_store import JobStore

_PAYLOAD = {"file_bytes_b64": "AAA", "filename": "a.pdf", "mime": "application/pdf"}


def _payload(store: JobStore, job_id: str):
    return store._conn.execute(
        "SELECT payload FROM jobs WHERE job_id = ?", (job_id,)
    ).fetchone()[0]


def _claimed_long_ago(tmp_path) -> JobStore:
    store = JobStore(db_path=str(tmp_path / "jobs.db"))
    store.enqueue("j1", "doc-1", _PAYLOAD)
    assert store.claim_next("worker-1") is not None
    store._conn.execute("UPDATE jobs SET claimed_at = 1 WHERE job_id = 'j1'")
    return store


def test_a_job_failed_by_the_sweep_loses_its_payload(tmp_path):
    store = _claimed_long_ago(tmp_path)
    store.release_stale_claims(stale_seconds=60, max_attempts=1)
    assert store.get("j1")["status"] == "failed"
    assert _payload(store, "j1") is None


def test_a_job_released_by_the_sweep_keeps_its_payload(tmp_path):
    store = _claimed_long_ago(tmp_path)
    assert store.release_stale_claims(stale_seconds=60, max_attempts=3) == 1
    assert store.get("j1")["status"] == "pending"
    assert store.claim_next("worker-2")["payload"] == _PAYLOAD


def test_no_attempt_limit_never_clears_the_payload(tmp_path):
    store = _claimed_long_ago(tmp_path)
    assert store.release_stale_claims(stale_seconds=60) == 1
    assert _payload(store, "j1") is not None
