from podcast_agent.tts.chunks import split_script


def test_short_script_is_one_chunk():
    assert split_script("One. Two? Three!") == ["One. Two? Three!"]


def test_splits_at_sentence_ends_within_the_limit():
    script = " ".join(f"Sentence number {i}." for i in range(200))
    chunks = split_script(script, max_chars=100)
    assert all(len(c) <= 100 for c in chunks)
    assert all(c.endswith(".") for c in chunks)  # no sentence cut in half
    assert " ".join(chunks) == script  # nothing lost or reordered


def test_run_on_sentence_is_split_at_spaces():
    script = "word " * 100
    chunks = split_script(script, max_chars=50)
    assert all(len(c) <= 50 for c in chunks)
    assert " ".join(chunks).split() == script.split()
