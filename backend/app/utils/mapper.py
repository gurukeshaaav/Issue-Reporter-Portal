def snake_to_camel(name: str) -> str:
    """Convert snake_case text into camelCase."""
    parts = name.split("_")

    return parts[0] + "".join(
        word.capitalize() for word in parts[1:]
    )


def map_keys_to_camel(data):
    """Convert dictionary keys recursively into camelCase."""

    if isinstance(data, dict):
        return {
            snake_to_camel(key): map_keys_to_camel(value)
            for key, value in data.items()
        }

    elif isinstance(data, list):
        return [
            map_keys_to_camel(item)
            for item in data
        ]

    return data
