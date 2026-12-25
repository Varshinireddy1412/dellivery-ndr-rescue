import os
import time
import uuid
from collections import deque

import httpx
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv(
    "TMS_BASE_URL",
    "https://d2fx6o52qv8n2b.cloudfront.net"
)

API_KEY = os.getenv("TMS_API_KEY")


class TMSClient:

    def __init__(self, api_key=None):

        self.api_key = api_key or API_KEY
        self.base_url = BASE_URL.rstrip("/")

        # Read Streamlit Cloud Secrets
        try:
            import streamlit as st

            secret_key = st.secrets.get("TMS_API_KEY")
            secret_url = st.secrets.get("TMS_BASE_URL")

            if not self.api_key and secret_key:
                self.api_key = secret_key

            if secret_url:
                self.base_url = secret_url.rstrip("/")

        except Exception:
            pass

        if not self.api_key:
            raise ValueError("TMS_API_KEY is missing")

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