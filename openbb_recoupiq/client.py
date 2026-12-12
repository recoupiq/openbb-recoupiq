"""Zero-dependency Python client for RecoupIQ MCP free tools and paid agent parts."""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

DEFAULT_BASE_URL = "https://recoup-iq.tech"
COMPANY_NUMBER_RE = re.compile(r"^(?:[0-9ACDEFNPRSZ]{2}|OC|SO|NI)[0-9]{6}$")


class PaymentRequiredError(RuntimeError):
    """Raised when a paid endpoint returns HTTP 402 Payment Required."""

    def __init__(self, status: int, payload: dict[str, Any]):
        self.status = status
        self.payload = payload
        msg = payload.get("message") or payload.get("error") or "Payment Required"
        super().__init__(f"HTTP {status}: {msg}")


def normalize_company_number(raw: str) -> str:
    """Normalizes a UK Companies House number to 8 uppercase characters."""
    clean = raw.strip().upper().replace(" ", "")
    if clean.isdigit() and 1 <= len(clean) <= 8:
        clean = clean.zfill(8)
    if not COMPANY_NUMBER_RE.match(clean):
        raise ValueError(f"Invalid UK company number: {raw}")
    return clean


class RecoupIQClient:
    """Client for RecoupIQ UK statutory endpoints."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: int = 20,
    ) -> None:
        self.api_key = (api_key or os.getenv("RECOUPIQ_API_KEY") or "").strip() or None
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _mcp_free_call(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        payload = json.dumps(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {"name": name, "arguments": arguments},
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}/mcp/free",
            data=payload,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
                "User-Agent": "openbb-recoupiq/0.1.0",
            },
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        if "error" in body:
            raise RuntimeError(f"MCP error: {body['error']}")
        result = body.get("result") or {}
        if result.get("isError"):
            text = (result.get("content") or [{}])[0].get("text", "MCP tool error")
            raise RuntimeError(text)
        text = (result.get("content") or [{}])[0].get("text", "{}")
        return json.loads(text)

    def company_status(self, company_number: str) -> dict[str, Any]:
        """Returns dated company status, late filings, and insolvency flag without an API key."""
        cn = normalize_company_number(company_number)
        return self._mcp_free_call("company_status", {"companyNumber": cn})

    def company_status_batch(self, company_numbers: list[str]) -> dict[str, Any]:
        """Checks up to 25 UK companies in one keyless call."""
        normalized = [normalize_company_number(cn) for cn in company_numbers]
        return self._mcp_free_call("company_status_batch", {"companyNumbers": normalized})

    def sector_payment_days(self, sic_division: str) -> dict[str, Any]:
        """Returns median payment days for a 2-digit UK SIC division without an API key."""
        return self._mcp_free_call("sector_payment_days", {"sicDivision": str(sic_division).strip()})

    def company_part(
        self,
        part_id: str,
        company_number: str | None = None,
        name: str | None = None,
    ) -> dict[str, Any]:
        """Calls a paid single-part endpoint (/api/v1/agent/{part_id}) with a Bearer key."""
        part = part_id.strip().upper()
        params: dict[str, str] = {}
        if company_number:
            params["company_number"] = normalize_company_number(company_number)
        if name:
            params["name"] = name.strip()
        qs = f"?{urllib.parse.urlencode(params)}" if params else ""
        headers = {
            "Accept": "application/json",
            "User-Agent": "openbb-recoupiq/0.1.0",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        req = urllib.request.Request(f"{self.base_url}/api/v1/agent/{urllib.parse.quote(part)}{qs}", headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", "replace")
            try:
                err_json = json.loads(raw)
            except json.JSONDecodeError:
                err_json = {"error": raw}
            if exc.code == 402:
                raise PaymentRequiredError(402, err_json) from exc
            raise RuntimeError(f"HTTP {exc.code}: {err_json}") from exc


def company_status(company_number: str) -> dict[str, Any]:
    return RecoupIQClient().company_status(company_number)


def company_status_batch(company_numbers: list[str]) -> dict[str, Any]:
    return RecoupIQClient().company_status_batch(company_numbers)


def sector_payment_days(sic_division: str) -> dict[str, Any]:
    return RecoupIQClient().sector_payment_days(sic_division)


def company_part(part_id: str, company_number: str | None = None, api_key: str | None = None) -> dict[str, Any]:
    return RecoupIQClient(api_key=api_key).company_part(part_id, company_number=company_number)
