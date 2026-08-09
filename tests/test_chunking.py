from contractKit import chunk_text


def test_empty_input():
    assert chunk_text("") == []
    assert chunk_text(None) == []


def test_short_text_is_single_chunk():
    text = "A short contract."
    assert chunk_text(text, max_chars=50) == [text]


def test_splits_on_paragraph_boundaries():
    text = "AAAAAA\n\nBBBBBB\n\nCCCCCC"
    chunks = chunk_text(text, max_chars=15, overlap=0)
    assert chunks == ["AAAAAA\n\nBBBBBB", "CCCCCC"]


def test_overlap_carried_between_chunks():
    text = "AAAAAA\n\nBBBBBB\n\nCCCCCC"
    chunks = chunk_text(text, max_chars=15, overlap=3)
    assert chunks[1] == "BBB\n\nCCCCCC"


def test_single_long_paragraph_is_hard_sliced():
    paragraph = "x" * 100
    chunks = chunk_text(paragraph, max_chars=40, overlap=0)
    assert all(len(c) <= 40 for c in chunks)
    assert "".join(chunks) == paragraph


def test_all_chunks_within_budget_except_tail():
    text = "\n\n".join("Paragraph %d " % i * 5 for i in range(20))
    chunks = chunk_text(text, max_chars=100, overlap=20)
    assert len(chunks) > 1
    for chunk in chunks[:-1]:
        assert len(chunk) <= 100
