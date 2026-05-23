import os
from typing import Any
from urllib.parse import urljoin

import httpx


class RedmineClient:
    def __init__(self, base_url: str | None = None, api_key: str | None = None):
        self.base_url = (base_url or os.environ.get("REDMINE_URL", "")).rstrip("/")
        self.api_key = api_key or os.environ.get("REDMINE_API_KEY", "")
        self._client = httpx.Client(
            base_url=self.base_url,
            headers={
                "X-Redmine-API-Key": self.api_key,
                "Content-Type": "application/json",
            },
            timeout=30,
        )

    def _get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        resp = self._client.get(f"{path}.json", params=params)
        resp.raise_for_status()
        return resp.json()

    def _post(self, path: str, data: dict[str, Any]) -> dict[str, Any]:
        resp = self._client.post(f"{path}.json", json=data)
        resp.raise_for_status()
        return resp.json()

    def _put(self, path: str, data: dict[str, Any]) -> dict[str, Any]:
        resp = self._client.put(f"{path}.json", json=data)
        resp.raise_for_status()
        return resp.json()

    def _delete(self, path: str) -> None:
        resp = self._client.delete(f"{path}.json")
        resp.raise_for_status()

    def list_projects(self, limit: int = 100, offset: int = 0) -> list[dict[str, Any]]:
        data = self._get("/projects", {"limit": limit, "offset": offset})
        return data.get("projects", [])

    def get_project(self, project_id: int | str) -> dict[str, Any]:
        return self._get(f"/projects/{project_id}")

    def list_issues(
        self,
        project_id: int | None = None,
        status_id: str = "*",
        limit: int = 100,
        offset: int = 0,
        **filters: Any,
    ) -> list[dict[str, Any]]:
        params: dict[str, Any] = {
            "status_id": status_id,
            "limit": limit,
            "offset": offset,
            **filters,
        }
        if project_id:
            params["project_id"] = project_id
        data = self._get("/issues", params)
        return data.get("issues", [])

    def get_issue(self, issue_id: int, include: str | None = None) -> dict[str, Any]:
        params = {}
        if include:
            params["include"] = include
        return self._get(f"/issues/{issue_id}", params)

    def create_issue(self, issue_data: dict[str, Any]) -> dict[str, Any]:
        return self._post("/issues", {"issue": issue_data})

    def update_issue(self, issue_id: int, issue_data: dict[str, Any]) -> dict[str, Any]:
        return self._put(f"/issues/{issue_id}", {"issue": issue_data})

    def delete_issue(self, issue_id: int) -> None:
        self._delete(f"/issues/{issue_id}")

    def list_time_entries(
        self,
        project_id: int | None = None,
        issue_id: int | None = None,
        user_id: int | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"limit": limit, "offset": offset}
        if project_id:
            params["project_id"] = project_id
        if issue_id:
            params["issue_id"] = issue_id
        if user_id:
            params["user_id"] = user_id
        data = self._get("/time_entries", params)
        return data.get("time_entries", [])

    def create_time_entry(self, entry_data: dict[str, Any]) -> dict[str, Any]:
        return self._post("/time_entries", {"time_entry": entry_data})

    def list_users(self, limit: int = 100, offset: int = 0) -> list[dict[str, Any]]:
        data = self._get("/users", {"limit": limit, "offset": offset})
        return data.get("users", [])

    def get_current_user(self) -> dict[str, Any]:
        return self._get("/users/current")

    def list_trackers(self) -> list[dict[str, Any]]:
        data = self._get("/trackers")
        return data.get("trackers", [])

    def list_issue_statuses(self) -> list[dict[str, Any]]:
        data = self._get("/issue_statuses")
        return data.get("issue_statuses", [])

    def list_versions(self, project_id: int) -> list[dict[str, Any]]:
        data = self._get(f"/projects/{project_id}/versions")
        return data.get("versions", [])

    def list_memberships(self, project_id: int) -> list[dict[str, Any]]:
        data = self._get(f"/projects/{project_id}/memberships")
        return data.get("memberships", [])

    def list_wiki_pages(self, project_id: int | str) -> list[dict[str, Any]]:
        data = self._get(f"/projects/{project_id}/wiki/index")
        return data.get("wiki_pages", [])

    def get_wiki_page(
        self,
        project_id: int | str,
        title: str,
        include: str | None = None,
        version: int | None = None,
    ) -> dict[str, Any]:
        path = f"/projects/{project_id}/wiki/{title}"
        if version is not None:
            path = f"{path}/{version}"
        params = {}
        if include:
            params["include"] = include
        return self._get(path, params)

    def create_or_update_wiki_page(
        self,
        project_id: int | str,
        title: str,
        text: str,
        comments: str | None = None,
        version: int | None = None,
        uploads: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        data: dict[str, Any] = {"text": text}
        if comments:
            data["comments"] = comments
        if version is not None:
            data["version"] = version
        if uploads:
            data["uploads"] = uploads
        return self._put(f"/projects/{project_id}/wiki/{title}", {"wiki_page": data})

    def delete_wiki_page(self, project_id: int | str, title: str) -> None:
        self._delete(f"/projects/{project_id}/wiki/{title}")

    def upload_file(self, content: str, filename: str, content_type: str = "application/octet-stream") -> dict[str, Any]:
        resp = self._client.post(
            "/uploads.json",
            content=content,
            headers={
                "X-Redmine-API-Key": self.api_key,
                "Content-Type": content_type,
            },
        )
        resp.raise_for_status()
        return resp.json()
