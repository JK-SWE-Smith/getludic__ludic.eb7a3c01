import json
from collections.abc import MutableMapping
from typing import Any

from starlette.datastructures import (
    URL,
    FormData,
    QueryParams,
    URLPath,
)
from starlette.datastructures import Headers as BaseHeaders

from ludic import types

__all__ = ("FormData", "Headers", "QueryParams", "URL", "URLPath")


class Headers(BaseHeaders):
    """An immutable, case-insensitive multi-dict representing HTTP headers."""

    def __init__(self, headers: (types.Headers | None)=None, raw: (list[
        tuple[bytes, bytes]] | None)=None, scope: (MutableMapping[str, Any] |
        None)=None) ->None:
        """TODO: Implement this function"""
        # Determine which parameter to use (priority: raw > headers > scope)
        if raw is not None:
            # raw is already in the correct format (list of byte tuples)
            super().__init__(raw=raw)
        elif headers is not None:
            # Convert headers to list of byte tuples
            if isinstance(headers, Headers):
                # If already a Headers instance, use raw directly
                super().__init__(raw=list(headers.raw()))
            else:
                # Convert to list of byte tuples
                converted = []
                for key, value in headers.items():
                    if isinstance(key, str):
                        key = key.encode("latin-1")
                    if isinstance(value, str):
                        value = value.encode("latin-1")
                    converted.append((key, value))
                super().__init__(raw=converted)
        elif scope is not None:
            # Extract headers from scope
            super().__init__(scope=scope)
        else:
            # No arguments provided, initialize with empty headers
            super().__init__(raw=[])
