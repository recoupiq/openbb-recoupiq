"""Optional OpenBB Platform provider registration for openbb-recoupiq."""

from __future__ import annotations

from typing import Any

from .client import RecoupIQClient

try:
    from openbb_core.provider.abstract.provider import Provider  # type: ignore
except ImportError:  # OpenBB core is optional for standalone agent usage.
    Provider = None


class RecoupIQUKCompanyFetcher:
    """Thin fetcher wrapper for equity, credit, and corporate diligence workflows."""

    @staticmethod
    def fetch_status(company_number: str) -> dict[str, Any]:
        return RecoupIQClient().company_status(company_number)

    @staticmethod
    def fetch_part(part_id: str, company_number: str, api_key: str | None = None) -> dict[str, Any]:
        return RecoupIQClient(api_key=api_key).company_part(part_id, company_number=company_number)


if Provider is not None:
    recoupiq_provider = Provider(
        name="recoupiq",
        website="https://recoup-iq.tech/developers",
        description="Dated UK Companies House and Gazette statutory records. Indicators and facts only, not advice.",
        credentials=["api_key"],
    )
else:
    recoupiq_provider = {
        "name": "recoupiq",
        "website": "https://recoup-iq.tech/developers",
        "description": "Dated UK Companies House and Gazette statutory records. Facts only, not advice.",
        "credentials": ["RECOUPIQ_API_KEY (optional for keyless tools)"],
    }
