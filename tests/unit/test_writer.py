from podcast_agent.research.writers.evon import clean, has_repeated_lines


def test_clean_drops_bullets_and_blank_lines():
    assert (
        clean("- Hello.\n\n* Story one.\n•Story two.\n\n\n") == "Hello.\n\nStory one.\n\nStory two."
    )


def test_repeated_lines_found():
    looped = "Intro.\n\nThe government invites startups.\n\nThe government invites startups."
    assert has_repeated_lines(looped)


def test_distinct_lines_pass():
    assert not has_repeated_lines("Intro.\n\nStory one.\n\nStory two.")
