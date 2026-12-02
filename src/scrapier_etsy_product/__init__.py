"""Official Python client for the Scrapier ``etsy-product-info-by-url`` endpoint.

Scrape one Etsy listing in full: description, availability, badges and
highlights.

Reads one Etsy listing in full -- the description, the stock position,
the personalisation options, the category path and the images.

::

    from scrapier_etsy_product import EtsyProduct

    client = EtsyProduct(api_key="sk_live_...")   # or $SCRAPIER_API_KEY

    item = client.product(listing_id)
    # nested here, unlike the search endpoint
    print(item["title"], item["price"]["current"],
          item["available_quantity"], item["favorites"])

For many inputs at once there is ``client.bulk(...)``, which submits a
background job instead of paging.

:class:`AsyncEtsyProduct` is the same surface, awaited.

One package per endpoint: this one wraps ``etsy-product-info-by-url``
and nothing else. See the README for the other Scrapier endpoint
packages.

Create a key at https://app.scrapier.io/dashboard/api-keys.
"""
from ._endpoints import ENDPOINT, ITEMS_KEY, SLUG, BULK_INPUT_KEY, RENDER_VALUES
from ._http import DEFAULT_BASE_URL, ENV_API_KEY, ENV_BASE_URL
from ._version import __version__
from .async_client import AsyncEtsyProduct
from .client import EtsyProduct
from .errors import (
    APIError,
    AuthenticationError,
    BadRequestError,
    ConfigurationError,
    InsufficientCreditsError,
    JobFailedError,
    NotFoundError,
    RateLimitError,
    ScrapeTimeoutError,
    ScrapierError,
    ServerError,
    ServiceUnavailableError,
    TransportError,
)
from .jobs import AsyncJob, Job
from .models import Page

__all__ = [
    "__version__",
    "EtsyProduct",
    "AsyncEtsyProduct",
    "Page",
    "Job",
    "AsyncJob",
    "ScrapierError",
    "ConfigurationError",
    "TransportError",
    "APIError",
    "BadRequestError",
    "AuthenticationError",
    "InsufficientCreditsError",
    "NotFoundError",
    "RateLimitError",
    "ServiceUnavailableError",
    "ScrapeTimeoutError",
    "ServerError",
    "JobFailedError",
    "DEFAULT_BASE_URL",
    "ENV_API_KEY",
    "ENV_BASE_URL",
    "ENDPOINT",
    "SLUG",
    "ITEMS_KEY",
    "BULK_INPUT_KEY",
    "RENDER_VALUES",
]
