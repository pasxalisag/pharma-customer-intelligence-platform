
"""Text normalization utilities for synthetic identity data."""

from unidecode import unidecode

from config.settings import NAME_TRANSLITERATION_ENABLED


def normalize_name(
    name: str,
    transliterate: bool = NAME_TRANSLITERATION_ENABLED,
) -> str:
    """Normalize a personal name and optionally transliterate it."""

    if not isinstance(name, str):
        raise TypeError("Name must be a string.")

    normalized_name = " ".join(name.split())

    if not normalized_name:
        raise ValueError("Name cannot be empty.")

    if transliterate:
        normalized_name = unidecode(
            normalized_name,
            errors="strict",
        )

    normalized_name = " ".join(normalized_name.split())

    if not normalized_name:
        raise ValueError("Normalized name cannot be empty.")

    if not any(char.isalpha() for char in normalized_name):
        raise ValueError("Name must contain letters.")

    if not all(
        char.isalpha() or char in " -'"
        for char in normalized_name
    ):
        raise ValueError("Name contains invalid characters.")

    if transliterate and not normalized_name.isascii():
        raise ValueError("Transliterated name must be ASCII.")

    return normalized_name
