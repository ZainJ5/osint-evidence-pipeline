"""INS-10: deleting one candidate must never remove a blob that another candidate's snapshot points to."""

from pipeline.adapters.fakes import InMemoryBlobStore, in_memory_eraser, in_memory_repositories
from pipeline.core.snapshot.store import SnapshotStore

EMPTY_STATUS = b'{"status": "OK", "result": []}'  # byte-identical for many candidates


class RacingBlobStore(InMemoryBlobStore):
    """Runs `before_delete` once, just before the first blob delete: the worst moment for the race."""

    def __init__(self):
        super().__init__()
        self.before_delete = None

    def delete(self, key: str) -> None:
        hook, self.before_delete = self.before_delete, None
        if hook is not None:
            hook()
        super().delete(key)


def test_byte_identical_payloads_of_two_candidates_are_stored_under_different_keys(store, make_raw):
    fetch = make_raw("codeforces", "codeforces/user.status", EMPTY_STATUS)
    mine = store.freeze(fetch, "run-a", "cand-a")
    theirs = store.freeze(fetch, "run-b", "cand-b")
    assert mine.sha256 == theirs.sha256
    assert mine.object_key != theirs.object_key


def test_freeze_racing_a_delete_keeps_the_other_candidates_snapshot_loadable(make_raw):
    repos = in_memory_repositories()
    blobs = RacingBlobStore()
    store = SnapshotStore(blobs, repos.snapshots)
    fetch = make_raw("codeforces", "codeforces/user.status", EMPTY_STATUS)
    store.freeze(fetch, "run-a", "cand-a")
    frozen = []
    # Candidate b freezes the same bytes after the eraser chose candidate a's keys, before it deletes them.
    blobs.before_delete = lambda: frozen.append(store.freeze(fetch, "run-b", "cand-b"))

    in_memory_eraser(repos, blobs).delete_candidate("cand-a")

    assert repos.snapshots.list_by(candidate_id="cand-a") == []
    _, payload = store.load(frozen[0].id)
    assert payload == EMPTY_STATUS
