"""Deterministic resource scoped lock manager for parallel remediation"""

from __future__ import annotations

import asyncio
import time
from collections.abc import AsyncIterator, Sequence
from contextlib import asynccontextmanager
from dataclasses import dataclass


def git_lock_key(manifest_path: str) -> str:
    """Normalize a repo-relative Git path into canonical lock key"""
    normalized = manifest_path.strip().replace("\\", "/")
    while normalized.startswith("./"):
        normalized = normalized[2:]
    normalized = normalized.lstrip("/")
    return f"git:{normalized}"


def host_lock_key(hostname: str) -> str:
    """Normalize a NixOS host name into a canonical lock key"""
    return f"host:{hostname.strip().lower()}"


@dataclass(frozen=True)
class LockLease:
    """Metadata returned when a resource lock is acquired"""

    keys: tuple[str, ...]
    wait_s: float


class DeterministicLockManager:
    """Async lock manager acquiring resource keys in sorted order"""

    def __init__(self) -> None:
        self._locks: dict[str, asyncio.Lock] = {}
        self._versions: dict[str, int] = {}

    def version(self, key: str) -> int:
        """Return writee-version counter for key"""
        return self._versions.get(key, 0)

    def bump_version(self, key: str) -> int:
        """increment and return keys version after mutation"""
        new_version = self._versions.get(key, 0) + 1
        self._versions[key] = new_version
        return new_version

    def snapshot_versions(self) -> dict[str, int]:
        """return a snapshot of all current lock version counters"""
        return dict(self._versions)

    def is_locked(self, key: str) -> bool:
        """Return true is key is held by active run"""
        lock = self._locks.get(key)
        return lock is not None and lock.locked()

    def locked_keys(self) -> frozenset[str]:
        """Return the set of all held lock keys"""
        return frozenset(key for key, lock in self._locks.items() if lock.locked())

    @asynccontextmanager
    async def acquire(
        self,
        keys: str | Sequence[str],
        *,
        timeout_s: float | None = None,
    ) -> AsyncIterator[LockLease]:
        """Acquire one or more lock keys in sorted order and release on exit"""
        raw_keys = (keys,) if isinstance(keys, str) else tuple(keys)
        ordered = tuple(sorted(
            {key.strip() for key in raw_keys if key and key.strip()}
        ))
        if not ordered:
            yield LockLease(keys=(), wait_s=0.0)
            return

        start = time.monotonic()
        deadline = None if timeout_s is None else start + timeout_s
        acquired: list[asyncio.Lock] = []
        contended = False
        try:
            for key in ordered:
                lock = self._locks.setdefault(key, asyncio.Lock())
                if lock.locked():
                    contended = True
                if deadline is None:
                    await lock.acquire()
                else:
                    remaining = max(0.0, deadline - time.monotonic())
                    async with asyncio.timeout(remaining):
                        await lock.acquire()
                acquired.append(lock)
        except BaseException:
            for lock in reversed(acquired):
                lock.release()
            raise

        wait_s = time.monotonic() - start if contended else 0.0
        try:
            yield LockLease(keys=ordered, wait_s=wait_s)
        finally:
            for lock in reversed(acquired):
                lock.release()