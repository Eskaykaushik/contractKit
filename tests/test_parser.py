from contractKit.parser import split_into_clauses


def test_empty_input_returns_empty_list():
    assert split_into_clauses("") == []
    assert split_into_clauses(None) == []


def test_splits_on_blank_lines():
    text = "This agreement is confidential.\n\nTermination may occur anytime."
    assert split_into_clauses(text) == [
        "This agreement is confidential.",
        "Termination may occur anytime.",
    ]


def test_splits_on_bullets():
    text = "• This is clause one\n• This is clause two"
    assert split_into_clauses(text) == [
        "This is clause one",
        "This is clause two",
    ]


def test_splits_on_numbered_items():
    text = "1. First clause\n2. Second clause"
    assert split_into_clauses(text) == ["First clause", "Second clause"]


def test_normalizes_carriage_returns():
    text = "Clause A.\r\n\r\nClause B."
    assert split_into_clauses(text) == ["Clause A.", "Clause B."]
