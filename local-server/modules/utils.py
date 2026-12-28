import os
import re

from numpy import ma


def safe_cast_bool(obj, cls):
    if isinstance(obj, cls):
        return True
    else:
        return False


def safe_cast(obj, cls):
    if not isinstance(obj, cls):
        raise TypeError(f"Expected {cls.__name__}, got {type(obj).__name__}")
    return obj


def safe_convert(obj, cls):
    try:
        return cls(obj)
    except Exception as e:
        raise ValueError(f"Cannot convert {obj!r} to {cls.__name__}") from e


def get_env_or(s: str):
    if not isinstance(s, str):
        return s
    match = re.search(r"\.env\((.*?)\)", s)
    if match:
        return os.getenv(match.group(1)) or ""
    else:
        return s


def transform_env_values(obj):
    if isinstance(obj, dict):
        for key, value in obj.items():
            obj[key] = transform_env_values(value)
        return obj

    return get_env_or(obj)
