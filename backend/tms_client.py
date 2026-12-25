
import os
import time
import uuid
from collections import deque

import httpx
from dotenv import load_dotenv

load_dotenv()

# Default configuration from local environment
BASE_URL = os.getenv(
    "TMS_BASE_URL",
    "https://d2fx6o52qv8n2b.cloudfront.net"
)

API_KEY = os.getenv("TMS_API_KEY")

# Read Streamlit Cloud Secrets when available
try:
    import streamlit as st

    API_KEY = st.secrets.get("TMS_API_KEY", API_KEY)
    BASE_URL = st.secrets.get("TMS_BASE_URL", BASE_URL)

except Exception:
    pass


class TMSClient:

    def __init__(self, api_key=None):

        self.api_key = api_key or API_KEY

        if not self.api_key:
            raise ValueError("TMS API key is missing")

        self.base_url = BASE_URL.rstrip("/")

        self.client = httpx.Client(
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            },
            timeout=20
        )

        self.request_times = deque()

    def _rate_limit(self):
        """Limit requests to 25 per minute."""

        now = time.monotonic()

        while (
            self.request_times
            and now - self.request_times[0] >= 60
        ):
            self.request_times.popleft()

        if len(self.request_times) >= 25:

            wait_time = 60 - (
                now - self.request_times[0]
            )

            time.sleep(max(wait_time, 0))

            now = time.monotonic()

            while (
                self.request_times
                and now - self.request_times[0] >= 60
            ):
                self.request_times.popleft()

        self.request_times.append(time.monotonic())

    def request(
        self,
        method,
        path,
        params=None,
        json=None,
        idempotency_key=None
    ):

        url = f"{self.base_url}{path}"

        headers = {}

        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key

        for attempt in range(4):

            self._rate_limit()

            try:
                response = self.client.request(
                    method=method,
                    url=url,
                    params=params,
                    json=json,
                    headers=headers
                )

                if response.status_code == 429:

                    wait = int(
                        response.headers.get("Retry-After", "5")
                    )

                    if attempt < 3:
                        time.sleep(wait)
                        continue

                if (
                    response.status_code >= 500
                    and attempt < 3
                ):
                    time.sleep(2 ** attempt)
                    continue

                response.raise_for_status()

                if not response.content:
                    return {}

                return response.json()

            except (
                httpx.TimeoutException,
                httpx.TransportError
            ):

                if attempt == 3:
                    raise

                time.sleep(2 ** attempt)

        raise RuntimeError(
            "TMS request failed after retries"
        )

    def get_ndr_page(
        self,
        page=1,
        per_page=50,
        status="open"
    ):

        return self.request(
            "GET",
            "/v1/ndr",
            params={
                "status": status,
                "page": page,
                "per_page": per_page
            }
        )

    def get_all_ndr_events(self, status="open"):

        all_events = []
        page = 1

        while True:

            result = self.get_ndr_page(
                page=page,
                per_page=50,
                status=status
            )

            if isinstance(result, list):

                events = result
                next_page = (
                    page + 1 if len(events) == 50 else None
                )

            elif isinstance(result, dict):

                events = result.get("data")

                if events is None:
                    for key in (
                        "events",
                        "ndr_events",
                        "items",
                        "results"
                    ):
                        if isinstance(result.get(key), list):
                            events = result[key]
                            break

                if events is None:
                    raise ValueError(
                        "Unknown NDR response format"
                    )

                next_page = result.get("next_page")

            else:
                raise ValueError(
                    "Unexpected NDR response format"
                )

            all_events.extend(events)

            if not next_page:
                break

            page = (
                next_page
                if isinstance(next_page, int)
                else page + 1
            )

        return all_events

    def get_shipment(self, awb):

        return self.request(
            "GET",
            f"/v1/shipments/{awb}"
        )

    def schedule_reattempt(
        self,
        awb,
        date,
        slot,
        note=""
    ):

        return self.request(
            "POST",
            f"/v1/shipments/{awb}/reattempt",
            json={
                "date": date,
                "slot": slot,
                "note": note
            },
            idempotency_key=(
                f"reattempt-{awb}-{date}-{slot}"
            )
        )

    def update_address(
        self,
        awb,
        line1,
        landmark,
        city,
        pincode
    ):

        unique_value = uuid.uuid5(
            uuid.NAMESPACE_URL,
            f"{awb}|{line1}|{landmark}|{city}|{pincode}"
        )

        return self.request(
            "POST",
            f"/v1/shipments/{awb}/address",
            json={
                "line1": line1,
                "landmark": landmark,
                "city": city,
                "pincode": pincode
            },
            idempotency_key=(
                f"address-{awb}-{unique_value}"
            )
        )

    def check_pincode(self, pincode):

        return self.request(
            "GET",
            f"/v1/pincodes/{pincode}"
        )

    def switch_to_prepaid(self, awb):

        return self.request(
            "POST",
            f"/v1/shipments/{awb}/payment-mode",
            json={"mode": "prepaid"},
            idempotency_key=f"prepaid-{awb}"
        )

    def confirm_rto(self, awb, reason):

        return self.request(
            "POST",
            f"/v1/shipments/{awb}/rto",
            json={"reason": reason},
            idempotency_key=f"rto-{awb}"
        )

    def opt_out(self, awb):

        return self.request(
            "POST",
            f"/v1/shipments/{awb}/opt-out",
            json={},
            idempotency_key=f"optout-{awb}"
        )

    def close(self):
        self.client.close()
