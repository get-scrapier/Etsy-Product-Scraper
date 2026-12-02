"""Asynchronous client for ``etsy-product-info-by-url``.

A mirror of :mod:`scrapier_etsy_product.client`: same method names, same
arguments, same return shapes, awaited. The two send byte-identical
payloads because both build them through
:mod:`scrapier_etsy_product._params`, and a test asserts the two
surfaces stay in step.
"""
from __future__ import annotations

import asyncio
from typing import Any, Dict, Optional, Sequence, Union

import httpx

from . import _endpoints as ep
from . import _http
from . import _params as p
from .jobs import AsyncJob
from .models import Page

__all__ = ["AsyncEtsyProduct"]


class AsyncEtsyProduct:
    """Etsy Product from the Scrapier API.

    Scrape one Etsy listing in full: description, availability, badges and
    highlights.

    Reads one Etsy listing in full -- the description, the stock position,
    the personalisation options, the category path and the images.

    Every call is authenticated with your Scrapier API key, sent in the
    ``X-API-Key`` header. The key is read from the ``api_key`` argument
    or, failing that, the ``SCRAPIER_API_KEY`` environment variable.

    ::

        async with AsyncEtsyProduct() as client:
            item = await client.product(listing_id)
            # nested here, unlike the search endpoint
            print(item["title"], item["price"]["current"],
                  item["available_quantity"], item["favorites"])

    Worth knowing before you parse the output:

    * **``price`` here is a nested object**, not a number:
      ``price["current"]``, ``price["original"]``, ``price["currency"]`` and
      ``price["discount_percent"]``, plus ``min`` and ``max`` on the product
      shape for listings sold in a range. Measured live. Note that
      ``scrapier-etsy-search`` is the exception: its rows carry ``price`` as a
      plain number with the currency in a separate ``currency`` field.

    * ``render="browser"`` is the lever when a listing comes back thin: Etsy
      builds some of a page in JavaScript, and the plain fetch misses it. It
      costs time, which is why the server allows itself 180s here.

    Args:
        api_key: Your Scrapier key. Defaults to ``$SCRAPIER_API_KEY``.
        base_url: API root. Defaults to ``$SCRAPIER_BASE_URL`` or
            ``https://proxy.scrapier.io``.
        timeout: Per-request read timeout in seconds. The server allows
            itself 180s for this endpoint.
        max_retries: Retries for 429/503/5xx and transport failures, with
            jittered backoff that honours ``Retry-After``.
        http_client: An ``httpx.AsyncClient`` to reuse.
            When given, the caller owns closing it; otherwise this client
            manages its own.

    Raises:
        ConfigurationError: No API key was found.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        timeout: float = 240.0,
        max_retries: int = 3,
        http_client: Optional[httpx.AsyncClient] = None,
    ) -> None:
        self._config = _http.Config.build(api_key, base_url, timeout, max_retries)
        self._owns_client = http_client is None
        self._client = http_client or httpx.AsyncClient(
            timeout=self._config.http_timeout()
        )

    # ── lifecycle ─────────────────────────────────────────────────────────
    @property
    def base_url(self) -> str:
        return self._config.base_url

    async def aclose(self) -> None:
        """Close the underlying connection pool, if this client owns it."""
        if self._owns_client:
            await self._client.aclose()

    async def __aenter__(self) -> "AsyncEtsyProduct":
        return self

    async def __aexit__(self, *exc_info: Any) -> None:
        await self.aclose()

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return f"<AsyncEtsyProduct base_url={self._config.base_url!r}>"

    # ── transport ─────────────────────────────────────────────────────────
    async def _send(self, endpoint: str, request: Dict[str, Any]) -> Dict[str, Any]:
        """Send one request, retrying what is worth retrying."""
        headers = dict(self._config.headers())
        headers.update(request.pop("headers", None) or {})
        attempt = 0
        while True:
            response: Optional[httpx.Response] = None
            try:
                response = await self._client.request(
                    headers=headers, timeout=self._config.http_timeout(), **request
                )
            except httpx.HTTPError as exc:
                if not _http.should_retry(None, attempt, self._config.max_retries):
                    raise _http.wrap_transport_error(exc, endpoint) from exc
            else:
                if not _http.should_retry(response, attempt, self._config.max_retries):
                    return _http.raise_for_response(response, endpoint)
            await asyncio.sleep(_http.backoff_delay(attempt, response))
            attempt += 1

    # ── account ───────────────────────────────────────────────────────────
    async def account(self) -> Dict[str, Any]:
        """Who your Scrapier key belongs to, and what it has left. Free."""
        return await self._send("me", _http.account_request(self._config))

    async def credits(self) -> Optional[int]:
        """Credit balance on this key, or ``None`` if the API did not report one."""
        return ((await self.account()).get("credits") or {}).get("balance")

    # ── generic access ────────────────────────────────────────────────────
    async def fetch(
        self,
        params: Optional[Dict[str, Any]] = None,
        *,
        method: str = "POST",
    ) -> Page:
        """Call the endpoint with a raw payload and return one :class:`Page`."""
        body = await self._send(
            ep.SLUG, _http.v2_request(self._config, ep.SLUG, params or {}, method)
        )
        return _http.to_page(body, ep.SLUG, ep.ITEMS_KEY)

    async def _page(
        self, params: Dict[str, Any], method: str, items_key: Optional[str] = None
    ) -> Page:
        body = await self._send(
            ep.SLUG, _http.v2_request(self._config, ep.SLUG, params, method)
        )
        return _http.to_page(body, ep.SLUG, items_key or ep.ITEMS_KEY)

    # ── bulk jobs ─────────────────────────────────────────────────────────
    async def _poll(self, job_id: str) -> Dict[str, Any]:
        return await self._send(
            f"jobs/{job_id}", _http.job_request(self._config, job_id)
        )

    async def job(self, job_id: str) -> AsyncJob:
        """Re-attach to a job submitted earlier, by id, and poll it once."""
        handle = AsyncJob({"job": {"job_id": job_id}}, self._poll)
        return await handle.refresh()

    async def product_page(
        self,
        listing: Any,
        *,
        country: Optional[str] = None,
        currency: Optional[str] = None,
        language: Optional[str] = None,
        render: Optional[str] = None,
        use_proxy: Optional[bool] = None,
        raw_data: Optional[bool] = None,
        method: str = "POST",
    ) -> Page:
        """One record from ``etsy-product-info-by-url`` - 1 row, envelope included.

        Most callers want the plain record instead - see :meth:`product`.

        Args:
            listing: A listing id or a full listing URL. Ids may be ``int``
                    or ``str``.
            country: Two-letter country, which sets shipping and
                    availability.
            currency: Currency for the prices, e.g. ``USD``.
            language: Language for the copy.
            render: How to fetch the page: ``auto`` decides for you,
                    ``http`` is the fast plain fetch, ``browser`` renders and
                    is slower but gets JavaScript-built detail.
                One of :data:`RENDER_VALUES` -- auto, http, browser.
        """
        p.require(listing, None, "product_page")
        return await self._page(
            p.build(listing, country, currency, language, render, use_proxy, raw_data),
            method,
        )

    async def product(
        self,
        listing: Any,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Scrape one Etsy listing in full: description, availability, badges and highlights.

        One request, one record. Returns an empty dict when the API
        reports no record rather than raising.
        """
        page = await self.product_page(listing, **kwargs)
        return page.item or {}

    async def bulk(
        self,
        urls: Union[Any, Sequence[Any]],
        *,
        country: Optional[str] = None,
        currency: Optional[str] = None,
        language: Optional[str] = None,
        render: Optional[str] = None,
        max_items: Optional[int] = None,
        use_proxy: Optional[bool] = None,
        idempotency_key: Optional[str] = None,
    ) -> AsyncJob:
        """Submit many inputs as one background job.

        Where :meth:`product` runs one scrape inside the HTTP request,
        this queues the work and hands back a
        :class:`~scrapier_etsy_product.jobs.AsyncJob` to poll - the
        right shape for hundreds of inputs.

        ::

            job = await client.bulk([...], max_items=1000)
            rows = await job.wait(timeout=1800)

        Args:
            urls: One input or a sequence of them.
            max_items: Rows per input, up to 10,000.
            idempotency_key: Sent as an ``Idempotency-Key`` header for
                first-party callers that honour it. Measured against
                ``proxy.scrapier.io`` it makes no difference, because
                dedupe there is already keyed on the parameters.

        Submits are deduplicated server-side on the request's own
        parameters, so an identical request returns the job the first
        one created - **including when that job failed**. Vary a
        parameter to force a fresh attempt.
        """
        body = await self._send(
            ep.SLUG,
            _http.v1_request(
                self._config,
                ep.SLUG,
                p.bulk_build(
                    urls,
                    country,
                    currency,
                    language,
                    render,
                    max_items,
                    use_proxy,
                ),
                idempotency_key,
            ),
        )
        return AsyncJob(body, self._poll)
