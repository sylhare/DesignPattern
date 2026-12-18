from design_patterns import __version__, greeting


def test_smoke():
    assert __version__ == "0.1.0"
    assert greeting() == "Design Patterns in Python"
