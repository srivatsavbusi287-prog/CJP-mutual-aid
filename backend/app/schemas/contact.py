import re

INSTAGRAM_ID_PATTERN = re.compile(r"^[A-Za-z0-9._]{1,30}$")


def normalize_instagram_id(value: object) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("Enter a valid Instagram ID")

    normalized = value.strip().removeprefix("@").lower()
    if not normalized:
        return None
    if not INSTAGRAM_ID_PATTERN.fullmatch(normalized):
        raise ValueError(
            "Instagram ID may contain only letters, numbers, periods, and underscores"
        )
    return normalized
