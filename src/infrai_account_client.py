import json
import os
import time
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


@dataclass
class InfraiError(Exception):
    code: str
    detail: object
    status: int

    def __str__(self) -> str:
        return f"Infrai request rejected ({self.code})"


class InfraiAccountClient:
    base_url = "https://api.infrai.cc/v1"

    def __init__(self, api_key: str | None = None, opener=urlopen):
        self.api_key = api_key or os.environ.get("INFRAI_API_KEY")
        if not self.api_key:
            raise ValueError("INFRAI_API_KEY is required")
        self._opener = opener

    def usage_timeseries(self, customer_id: str, start: str, end: str) -> dict:
        query = urlencode({"customer_id": customer_id, "start": start, "end": end})
        return self._request("GET", "/account/usage/timeseries", query=query)

    def _request(self, method: str, path: str, query: str = "") -> dict:
        url = f"{self.base_url}{path}"
        if query:
            url = f"{url}?{query}"
        headers = {"Authorization": f"Bearer {self.api_key}", "Accept": "application/json"}
        for attempt in range(4):
            request = Request(url, method=method, headers=headers)
            try:
                response = self._opener(request, timeout=20)
                payload = json.loads(response.read().decode("utf-8"))
                status = getattr(response, "status", 200)
            except HTTPError as error:
                payload = json.loads(error.read().decode("utf-8"))
                status = error.code
            except URLError as error:
                raise RuntimeError(f"transport error: {error.reason}") from error

            if not payload.get("ok"):
                detail = payload.get("error", {})
                raise InfraiError(detail.get("code", "REQUEST_REJECTED"), detail, status)
            if status == 429 and attempt < 3:
                retry_after = getattr(response, "headers", {}).get("Retry-After") if "response" in locals() else None
                delay = float(retry_after) if retry_after else 2**attempt
                time.sleep(delay)
                continue
            if status >= 500:
                raise RuntimeError(f"server response: {status}")
            return payload
        raise RuntimeError("request retry limit reached")
