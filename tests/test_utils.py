import pytest

from utils import truncate_postcode


@pytest.mark.parametrize(
    "input_postcode, expected",
    [
        # Contains a space -> return part before the space
        ("SW1A 1AA", "SW1A"),
        ("E1 6AN", "E1"),
        ("SW1A  ", "SW1A"),
        # Length 5 -> return first 2 chars
        ("W24BU", "W2"),
        ("A1B2C", "A1"),
        # Length 6 -> return first 3 chars
        ("ABC123", "ABC"),
        ("XY1234", "XY1"),
        # Other lengths -> return first 4 chars (or full string if shorter)
        ("ABCDEFG", "ABCD"),  # length 7
        ("ABCD", "ABCD"),  # length 4
        ("ABC", "ABC"),  # shorter than 4 -> returns whole string
        ("", ""),  # empty string
    ],
)
def test_truncate_postcode_various_cases(input_postcode, expected):
    assert truncate_postcode(input_postcode) == expected
