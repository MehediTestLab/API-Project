"""Reusable API Client (Service Object Model) for DummyJSON."""

from __future__ import annotations

from typing import Any
import requests


class DummyJsonClient:
    BASE_URL = "https://dummyjson.com"

    def __init__(self, base_url: str = BASE_URL, timeout: int = 20) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def get_users(self, limit: int = 1) -> requests.Response:
        return self.session.get(f"{self.base_url}/users", params={"limit": limit}, timeout=self.timeout)

    def login(self, username: str, password: str, expires_in_mins: int = 30) -> requests.Response:
        response = self.session.post(
            f"{self.base_url}/auth/login",
            json={"username": username, "password": password, "expiresInMins": expires_in_mins},
            headers={"Content-Type": "application/json"},
            timeout=self.timeout,
        )
        # Keep client strictly stateless for Bearer-header tests (prevent Set-Cookie bleed across tests)
        self.session.cookies.clear()
        return response

    def get_auth_me(self, access_token: str | None = None) -> requests.Response:
        self.session.cookies.clear()
        headers: dict[str, str] = {}
        if access_token:
            headers["Authorization"] = f"Bearer {access_token}"
        return self.session.get(f"{self.base_url}/auth/me", headers=headers, timeout=self.timeout)

    def get_products(
        self,
        limit: int = 10,
        skip: int = 0,
        sort_by: str | None = None,
        order: str | None = None,
    ) -> requests.Response:
        params: dict[str, Any] = {"limit": limit, "skip": skip}
        if sort_by:
            params["sortBy"] = sort_by
        if order:
            params["order"] = order
        return self.session.get(f"{self.base_url}/products", params=params, timeout=self.timeout)

    def search_products(self, query: str) -> requests.Response:
        return self.session.get(f"{self.base_url}/products/search", params={"q": query}, timeout=self.timeout)

    def get_product(self, product_id: int | str) -> requests.Response:
        return self.session.get(f"{self.base_url}/products/{product_id}", timeout=self.timeout)
