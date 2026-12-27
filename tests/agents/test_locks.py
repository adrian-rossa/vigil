"""Unit tests for DeterministicLockManager."""

from __future__ import annotations

import asyncio

import pytest
from orchestrator.locks import DeterministicLockManager, git_lock_key, host_lock_key


def test_lock_key_normalization() -> None:
    assert git_lock_key(
        "./infra/apps/vigil-app.yaml"
    ) == "git:infra/apps/vigil-app.yaml"
    assert git_lock_key(
        "infra\\apps\\vigil-app.yaml"
    ) == "git:infra/apps/vigil-app.yaml"
    assert host_lock_key(
        "  Vigil-Worker-1 "
    ) == "host:vigil-worker-1"


async def test_different_keys_run_concurrently() -> None:
    dlm = DeterministicLockManager()
    both_entered = asyncio.Event()
    entered = 0

    async def worker(key: str) -> None:
        nonlocal entered
        async with dlm.acquire(key):
            entered += 1
            if entered == 2:
                both_entered.set()
            await asyncio.wait_for(both_entered.wait(), timeout=1.0)

    await asyncio.gather(
        worker(git_lock_key("apps/app-backend.yaml")),
        worker(git_lock_key("apps/internal-worker.yaml")),
    )
    assert dlm.locked_keys() == frozenset()


async def test_same_key_serializes_and_records_wait() -> None:
    dlm = DeterministicLockManager()
    events: list[str] = []
    first_acquired = asyncio.Event()
    wait_recorded = 0.0

    async def first() -> None:
        async with dlm.acquire(git_lock_key("apps/vigil-app.yaml")):
            events.append("first_enter")
            first_acquired.set()
            await asyncio.sleep(0.05)
            events.append("first_exit")

    async def second() -> None:
        nonlocal wait_recorded
        await first_acquired.wait()
        async with dlm.acquire(git_lock_key("apps/vigil-app.yaml")) as lease:
            wait_recorded = lease.wait_s
            events.append("second_enter")

    await asyncio.gather(first(), second())
    assert events == ["first_enter", "first_exit", "second_enter"]
    assert wait_recorded >= 0.03


async def test_multi_key_reverse_order_does_not_deadlock() -> None:
    dlm = DeterministicLockManager()
    k1 = git_lock_key("apps/a.yaml")
    k2 = host_lock_key("vigil-worker-1")

    async def task_a() -> None:
        async with dlm.acquire([k1, k2]) as lease:
            assert lease.keys == tuple(sorted([k1, k2]))
            await asyncio.sleep(0.01)

    async def task_b() -> None:
        async with dlm.acquire([k2, k1]) as lease:
            assert lease.keys == tuple(sorted([k1, k2]))
            await asyncio.sleep(0.01)

    await asyncio.wait_for(asyncio.gather(task_a(), task_b()), timeout=1.0)
    assert not dlm.is_locked(k1)
    assert not dlm.is_locked(k2)


async def test_timeout_unwinds_already_acquired_locks() -> None:
    dlm = DeterministicLockManager()
    k1 = git_lock_key("apps/a.yaml")
    k2 = git_lock_key("apps/b.yaml")
    held = asyncio.Event()
    release = asyncio.Event()

    async def holder() -> None:
        async with dlm.acquire(k2):
            held.set()
            await release.wait()

    holder_task = asyncio.create_task(holder())
    await held.wait()

    with pytest.raises(TimeoutError):
        async with dlm.acquire([k1, k2], timeout_s=0.05):
            pass

    # k1 must have been released when acquiring k2 timed out.
    assert not dlm.is_locked(k1)
    assert dlm.is_locked(k2)

    release.set()
    await holder_task
    assert dlm.locked_keys() == frozenset()


def test_version_counter_tracks_mutations_per_key() -> None:
    dlm = DeterministicLockManager()
    key = git_lock_key("apps/vigil-app.yaml")
    assert dlm.version(key) == 0
    assert dlm.bump_version(key) == 1
    assert dlm.version(key) == 1
    assert dlm.version(git_lock_key("apps/other.yaml")) == 0


async def test_uncontended_acquire_reports_zero_wait() -> None:
    dlm = DeterministicLockManager()
    async with dlm.acquire(git_lock_key("apps/vigil-app.yaml")) as lease:
        assert lease.wait_s == 0.0