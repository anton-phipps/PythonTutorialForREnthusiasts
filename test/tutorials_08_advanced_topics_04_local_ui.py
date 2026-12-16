"""Auto-generated from tutorials/08_advanced_topics/04_local_ui.md. Do not edit by hand."""

# Source: tutorials/08_advanced_topics/04_local_ui.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
