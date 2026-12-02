"""The one endpoint this package wraps: ``etsy-product-info-by-url``.

It is a single record, so ``next_cursor`` is always null.

``ITEMS_KEY`` is the envelope key holding the record, taken from a live
response rather than from a schema.
"""
from __future__ import annotations

from typing import NamedTuple, Tuple

__all__ = [
    "Endpoint",
    "ENDPOINT",
    "SLUG",
    "ITEMS_KEY",
    "TERMINAL_JOB_STATUSES",
    "BULK_INPUT_KEY",
    "RENDER_VALUES",
]


class Endpoint(NamedTuple):
    """Where to send, what to read back, and how long the server allows."""

    slug: str
    items_key: str
    timeout_sec: int
    paginated: bool


#: ``etsy-product-info-by-url`` - Etsy Product.
ENDPOINT = Endpoint(
    slug="etsy-product-info-by-url",
    items_key="product",
    timeout_sec=180,
    paginated=False,
)

#: Convenience aliases.
SLUG = ENDPOINT.slug
ITEMS_KEY = ENDPOINT.items_key

#: Statuses a v1 job never leaves.
TERMINAL_JOB_STATUSES = frozenset({"completed", "failed", "partial"})

#: What the array of inputs is called on the v1 job form.
BULK_INPUT_KEY = "urls"

# ── accepted values, so you can validate before spending a request ────

#: ``render`` - How to fetch the page: ``auto`` decides for you, ``http`` is the fast plain fetch, ``browser`` renders and is slower but
RENDER_VALUES: Tuple[str, ...] = ("auto", "http", "browser")
