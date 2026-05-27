import time
from io import BytesIO

import requests


class GitLabClient:
    def __init__(self, base_url: str, token: str, upload_delay_ms: int = 200):
        self._base = base_url.rstrip("/")
        self._headers = {"PRIVATE-TOKEN": token}
        self._delay = upload_delay_ms / 1000

    def fetch_all_users(self) -> list:
        users = []
        page = 1
        while True:
            resp = requests.get(
                f"{self._base}/api/v4/users",
                headers=self._headers,
                params={"per_page": 100, "page": page},
            )
            resp.raise_for_status()
            batch = resp.json()
            if not batch:
                break
            users.extend(batch)
            page += 1
        return users

    def fetch_user(self, user_id: int) -> dict:
        resp = requests.get(
            f"{self._base}/api/v4/users/{user_id}",
            headers=self._headers,
        )
        resp.raise_for_status()
        return resp.json()

    def upload_avatar(self, user_id: int, png: BytesIO) -> None:
        resp = requests.put(
            f"{self._base}/api/v4/users/{user_id}",
            headers=self._headers,
            files={"avatar": ("avatar.png", png, "image/png")},
        )
        resp.raise_for_status()
        time.sleep(self._delay)
