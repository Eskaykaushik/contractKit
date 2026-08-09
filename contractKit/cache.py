from __future__ import annotations

import hashlib
import json
import os
from abc import ABC, abstractmethod


def cache_key(provider: str, model: str, temperature: float, prompt: str, json_mode: bool) -> str:
    """Build a stable cache key for a given provider call."""
    raw = f"{provider}|{model}|{temperature}|{json_mode}|{prompt}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


class BaseCache(ABC):
    @abstractmethod
    def get(self, key: str):
        """Return the cached value, or None on a miss."""

    @abstractmethod
    def set(self, key: str, value: str) -> None:
        """Store a value for later retrieval."""


class MemoryCache(BaseCache):
    """In-process cache. Fast, but lost between runs."""

    def __init__(self):
        self._data = {}

    def get(self, key):
        return self._data.get(key)

    def set(self, key, value):
        self._data[key] = value

    def clear(self):
        self._data.clear()


class DiskCache(BaseCache):
    """JSON files on disk. Survives restarts; safe to share across runs."""

    def __init__(self, directory: str):
        self.directory = directory
        os.makedirs(directory, exist_ok=True)

    def _path(self, key):
        return os.path.join(self.directory, f"{key}.json")

    def get(self, key):
        try:
            with open(self._path(key), encoding="utf-8") as handle:
                return json.load(handle)
        except (OSError, ValueError):
            return None

    def set(self, key, value):
        with open(self._path(key), "w", encoding="utf-8") as handle:
            json.dump(value, handle)
