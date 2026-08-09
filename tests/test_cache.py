from contractKit import DiskCache, MemoryCache, cache_key


def test_cache_key_is_stable():
    assert cache_key("openai", "gpt-4o-mini", 0.3, "hello", True) == cache_key(
        "openai", "gpt-4o-mini", 0.3, "hello", True
    )
    assert cache_key("openai", "gpt-4o-mini", 0.3, "hello", True) != cache_key(
        "openai", "gpt-4o-mini", 0.3, "hello", False
    )


def test_memory_cache_roundtrip():
    cache = MemoryCache()
    key = cache_key("openai", "m", 0.3, "p", True)

    assert cache.get(key) is None
    cache.set(key, '{"clauses": []}')
    assert cache.get(key) == '{"clauses": []}'
    cache.clear()
    assert cache.get(key) is None


def test_disk_cache_roundtrip(tmp_path):
    cache = DiskCache(str(tmp_path / "cache"))
    key = cache_key("anthropic", "claude", 0.2, "prompt", False)

    assert cache.get(key) is None
    cache.set(key, "cached-value")
    assert cache.get(key) == "cached-value"

    reloaded = DiskCache(str(tmp_path / "cache"))
    assert reloaded.get(key) == "cached-value"
