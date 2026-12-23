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
from __future__ import annotations

import httpx
import pytest

from orbit_meshery import (
    MesheryAuthenticationError,
    MesheryClient,
    MesheryConfig,
    MesheryError,
    MesheryNotFoundError,
)


def _client(
    handler: httpx.MockTransport,
    *,
    token: str | None = "test-token",
    max_response_bytes: int = 2_097_152,
) -> tuple[MesheryClient, httpx.AsyncClient]:
    transport = httpx.AsyncClient(transport=handler)
    config = MesheryConfig(
        base_url="https://meshery.example.test",
        token=token,
        max_response_bytes=max_response_bytes,
    )
    return MesheryClient(config, client=transport), transport


def test_config_validates_url_and_hides_token() -> None:
    config = MesheryConfig(base_url="https://meshery.example.test", token="secret-token")

    assert "secret-token" not in repr(config)
    with pytest.raises(ValueError, match="absolute HTTP"):
        MesheryConfig(base_url="meshery.example.test")


@pytest.mark.asyncio
async def test_list_models_sends_bounded_query_and_meshery_auth() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert request.url.path == "/api/registry/models"
        assert request.url.params["page"] == "2"
        assert request.url.params["pageSize"] == "50"
        assert request.url.params["trim"] == "true"
        assert request.headers["token"] == "test-token"
        assert "provider=Meshery" in request.headers["cookie"]
        assert "token=test-token" in request.headers["cookie"]
        return httpx.Response(200, json={"models": [{"name": "kubernetes"}]})

    meshery, transport = _client(httpx.MockTransport(handler))
    assert await meshery.list_models(page=2, page_size=50) == {"models": [{"name": "kubernetes"}]}
    await meshery.aclose()
    assert not transport.is_closed
    await transport.aclose()


@pytest.mark.asyncio
async def test_get_model_uses_canonical_registry_route() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/registry/models/kubernetes"
        assert request.url.params["version"] == "1.0.0"
        return httpx.Response(200, json={"models": [{"name": "kubernetes", "version": "1.0.0"}]})

    meshery, transport = _client(httpx.MockTransport(handler), token=None)
    models = await meshery.get_model("kubernetes", version="1.0.0")
    assert models["models"][0]["version"] == "1.0.0"
    await transport.aclose()


@pytest.mark.asyncio
async def test_component_pagination_rejects_unbounded_values() -> None:
    meshery, transport = _client(httpx.MockTransport(lambda _: httpx.Response(200, json={})))
    with pytest.raises(ValueError, match="page_size"):
        await meshery.list_model_components("kubernetes", page_size=501)
    with pytest.raises(ValueError, match="page"):
        await meshery.list_models(page=-1)
    await transport.aclose()


@pytest.mark.asyncio
async def test_authentication_and_not_found_errors_are_sanitized() -> None:
    def forbidden(_: httpx.Request) -> httpx.Response:
        return httpx.Response(403, text="private provider response")

    meshery, transport = _client(httpx.MockTransport(forbidden))
    with pytest.raises(MesheryAuthenticationError) as exc_info:
        await meshery.list_models()
    assert "private provider response" not in str(exc_info.value)
    await transport.aclose()

    meshery, transport = _client(
        httpx.MockTransport(lambda _: httpx.Response(404, text="private provider response"))
    )
    with pytest.raises(MesheryNotFoundError):
        await meshery.get_model("missing")
    await transport.aclose()


@pytest.mark.asyncio
async def test_oversized_response_is_rejected() -> None:
    meshery, transport = _client(
        httpx.MockTransport(lambda _: httpx.Response(200, content=b"x" * 1_025)),
        max_response_bytes=1_024,
    )
    with pytest.raises(MesheryError, match="size limit"):
        await meshery.list_models()
    await transport.aclose()


@pytest.mark.asyncio
async def test_invalid_model_name_is_rejected_before_request() -> None:
    meshery, transport = _client(httpx.MockTransport(lambda _: httpx.Response(200, json={})))
    with pytest.raises(ValueError, match="registry name"):
        await meshery.get_model("")
    await transport.aclose()
