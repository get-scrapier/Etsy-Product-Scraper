# Changelog

All notable changes to `scrapier-etsy-product` are recorded here. This
project follows [Semantic
Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-10-28

First release. Wraps the `etsy-product-info-by-url` endpoint.

### Added

- `EtsyProduct` and `AsyncEtsyProduct`, with identical surfaces.
- `product` and `product_page`.
- `bulk()` and `job()` for the v1 background job form, with `Job`/`AsyncJob` handles that poll, wait and reattach by id.
- Accepted values exported as `RENDER_VALUES`, so a caller can validate before spending a request.
- A typed error hierarchy under `ScrapierError`, including `InsufficientCreditsError` carrying `.balance` and `.required`, and `RateLimitError` carrying `.retry_after`. 429/503/5xx and transport failures retry with jittered backoff; 400/401/404 and a 402 about the balance do not.
- `scrapier-etsy-product` command-line tool, JSON-only on stdout.
- `fetch()` as an escape hatch for parameters not yet wrapped.
- `py.typed`, so type checkers see the annotations.

### Renamed parameters

The wire name is kept in `_params.py` and nowhere else:

- `listing` for the wire's `urls`.

### Notes on the API

Measured against the live endpoint and documented in the README rather
than smoothed over:

- **``price`` here is a nested object**, not a number:
``price["current"]``, ``price["original"]``, ``price["currency"]`` and
``price["discount_percent"]``, plus ``min`` and ``max`` on the product
shape for listings sold in a range. Measured live. Note that
``scrapier-etsy-search`` is the exception: its rows carry ``price`` as a
plain number with the currency in a separate ``currency`` field.

- ``render="browser"`` is the lever when a listing comes back thin: Etsy
builds some of a page in JavaScript, and the plain fetch misses it. It
costs time, which is why the server allows itself 180s here.

[0.1.0]: https://github.com/devscraper-007/scrapier-etsy-product/releases/tag/v0.1.0
