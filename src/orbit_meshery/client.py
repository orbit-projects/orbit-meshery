# Copyright 2026 Orbit Contributors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Bounded asynchronous read client for Meshery's registry endpoints."""

from __future__ import annotations

import json
from typing import Any
from urllib.parse import quote

import httpx

from orbit_meshery.config import MesheryConfig
from orbit_meshery.errors import MesheryAuthenticationError, MesheryError, MesheryNotFoundError


class MesheryClient:
    """Read registered models and their components from one Meshery Server.

    Version 0.1 is deliberately read-only. Registry import, mutation, deletion, design deployment,
    GraphQL, and Meshery adapter-process lifecycle are outside this client's contract.
    """

    def __init__(self, config: MesheryConfig, *, client: httpx.AsyncClient | None = None) -> None:
        self._config = config
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(
            timeout=config.timeout,
            verify=config.verify_tls,
            follow_redirects=False,
        )
        self._closed = False

    async def list_models(
        self,
        *,
        page: int = 0,
        page_size: int = 100,
        search: str | None = None,
        version: str | None = None,
        include_components: bool = False,
        include_relationships: bool = False,
        trim: bool = True,
    ) -> dict[str, Any]:
        """Return one bounded registry page of models.

        The response remains a JSON mapping because Meshery's generated schemas evolve
        independently of this package. Pagination is explicit; the method never requests an
        unbounded ``all`` page.
        """
        if page < 0:
            raise ValueError("page must be non-negative")
        if not 1 <= page_size <= 500:
            raise ValueError("page_size must be between 1 and 500")
        params: dict[str, str | int | bool] = {
            "page": page,
            "pageSize": page_size,
            "components": include_components,
            "relationships": include_relationships,
            "trim": trim,
        }
        if search is not None:
            params["search"] = search
        if version is not None:
            params["version"] = version
        result = await self._request("GET", "/registry/models", params=params)
        if not isinstance(result, dict):
            raise MesheryError("Meshery returned an invalid registry page")
        return result

    async def get_model(
        self, name: str, *, version: str | None = None, trim: bool = True
    ) -> dict[str, Any]:
        """Return registry entries matching a model name, optionally filtered by version."""
        self._validate_name(name)
        params: dict[str, str | int | bool] = {"trim": trim}
        if version is not None:
            params["version"] = version
        result = await self._request(
            "GET", f"/registry/models/{quote(name, safe='')}", params=params
        )
        if not isinstance(result, dict):
            raise MesheryError("Meshery returned an invalid model response")
        return result

    async def list_model_components(
        self,
        model: str,
        *,
        page: int = 0,
        page_size: int = 100,
        search: str | None = None,
        version: str | None = None,
        trim: bool = True,
    ) -> dict[str, Any]:
        """Return one bounded page of components for a model."""
        self._validate_name(model)
        if page < 0:
            raise ValueError("page must be non-negative")
        if not 1 <= page_size <= 500:
            raise ValueError("page_size must be between 1 and 500")
        params: dict[str, str | int | bool] = {"page": page, "pageSize": page_size, "trim": trim}
        if search is not None:
            params["search"] = search
        if version is not None:
            params["version"] = version
        result = await self._request(
            "GET", f"/registry/models/{quote(model, safe='')}/components", params=params
        )
        if not isinstance(result, dict):
            raise MesheryError("Meshery returned an invalid component page")
        return result

    async def aclose(self) -> None:
        """Close the owned HTTP client; an injected client remains caller-owned."""
        if self._closed:
            return
        self._closed = True
        if self._owns_client:
            await self._client.aclose()

    async def __aenter__(self) -> MesheryClient:
        if self._closed:
            raise MesheryError("client is closed")
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.aclose()

    async def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, str | int | bool] | None = None,
    ) -> Any:
        if self._closed:
            raise MesheryError("client is closed")
        try:
            headers = {"Accept": "application/json"}
            cookies: dict[str, str] = {}
            if self._config.token is not None:
                headers["token"] = self._config.token
                cookies = {
                    "provider": self._config.provider,
                    "cloud.meshery.io_ref": "/",
                    "token": self._config.token,
                }
            async with self._client.stream(
                method,
                f"{self._config.api_root}/{path.lstrip('/')}",
                params=params,
                timeout=self._config.timeout,
                headers=headers,
                cookies=cookies,
            ) as response:
                if response.status_code in {401, 403}:
                    raise MesheryAuthenticationError(
                        f"Meshery rejected the request (HTTP {response.status_code})"
                    )
                if response.status_code == 404:
                    raise MesheryNotFoundError(
                        "Meshery registry entry was not found or is not visible"
                    )
                if response.is_error:
                    raise MesheryError(f"Meshery request failed (HTTP {response.status_code})")
                raw = bytearray()
                async for chunk in response.aiter_bytes():
                    if len(raw) + len(chunk) > self._config.max_response_bytes:
                        raise MesheryError("Meshery response exceeded the configured size limit")
                    raw.extend(chunk)
                try:
                    return json.loads(raw)
                except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                    raise MesheryError("Meshery returned invalid JSON") from exc
        except httpx.TimeoutException as exc:
            raise MesheryError("Meshery request timed out") from exc
        except httpx.TransportError as exc:
            raise MesheryError("Meshery transport failed") from exc

    @staticmethod
    def _validate_name(name: str) -> None:
        if not name or len(name) > 256 or "\x00" in name:
            raise ValueError("registry name must contain 1 to 256 characters")
