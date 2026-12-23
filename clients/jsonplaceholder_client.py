"""Reusable API Client (Service Object Model) for JSONPlaceholder."""

from __future__ import annotations

from typing import Any
import requests


class JsonPlaceholderClient:
    BASE_URL = "https://jsonplaceholder.typicode.com"

    def __init__(self, base_url: str = BASE_URL, timeout: int = 20) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def get_post(self, post_id: int | str) -> requests.Response:
        return self.session.get(f"{self.base_url}/posts/{post_id}", timeout=self.timeout)

    def get_post_comments(self, post_id: int) -> requests.Response:
        return self.session.get(f"{self.base_url}/posts/{post_id}/comments", timeout=self.timeout)

    def get_comments_by_post_id(self, post_id: int) -> requests.Response:
        return self.session.get(f"{self.base_url}/comments", params={"postId": post_id}, timeout=self.timeout)

    def create_post(self, payload: dict[str, Any]) -> requests.Response:
        return self.session.post(
            f"{self.base_url}/posts",
            json=payload,
            headers={"Content-type": "application/json; charset=UTF-8"},
            timeout=self.timeout,
        )

    def patch_post(self, post_id: int, payload: dict[str, Any]) -> requests.Response:
        return self.session.patch(
            f"{self.base_url}/posts/{post_id}",
            json=payload,
            headers={"Content-type": "application/json; charset=UTF-8"},
            timeout=self.timeout,
        )
