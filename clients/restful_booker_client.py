"""Reusable API Client (Service Object Model) for Restful-Booker."""

from __future__ import annotations

from typing import Any
import requests


class RestfulBookerClient:
    BASE_URL = "https://restful-booker.herokuapp.com"

    def __init__(self, base_url: str = BASE_URL, timeout: int = 20) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def ping(self) -> requests.Response:
        return self.session.get(f"{self.base_url}/ping", timeout=self.timeout)

    def get_booking_ids(self, params: dict[str, Any] | None = None) -> requests.Response:
        return self.session.get(f"{self.base_url}/booking", params=params, timeout=self.timeout)

    def get_booking(self, booking_id: int | str) -> requests.Response:
        return self.session.get(f"{self.base_url}/booking/{booking_id}", timeout=self.timeout)

    def create_booking(self, payload: dict[str, Any]) -> requests.Response:
        return self.session.post(
            f"{self.base_url}/booking",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=self.timeout,
        )

    def authenticate(self, username: str = "admin", password: str = "password123") -> requests.Response:
        return self.session.post(
            f"{self.base_url}/auth",
            json={"username": username, "password": password},
            headers={"Content-Type": "application/json"},
            timeout=self.timeout,
        )

    def update_booking(self, booking_id: int, payload: dict[str, Any], token: str) -> requests.Response:
        return self.session.put(
            f"{self.base_url}/booking/{booking_id}",
            json=payload,
            headers={"Content-Type": "application/json", "Cookie": f"token={token}"},
            timeout=self.timeout,
        )

    def partial_update_booking(self, booking_id: int, payload: dict[str, Any], token: str) -> requests.Response:
        return self.session.patch(
            f"{self.base_url}/booking/{booking_id}",
            json=payload,
            headers={"Content-Type": "application/json", "Cookie": f"token={token}"},
            timeout=self.timeout,
        )

    def delete_booking(self, booking_id: int, token: str | None = None) -> requests.Response:
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Cookie"] = f"token={token}"
        return self.session.delete(
            f"{self.base_url}/booking/{booking_id}",
            headers=headers,
            timeout=self.timeout,
        )
