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
"""Validated Meshery client configuration."""

from dataclasses import dataclass, field
from urllib.parse import urlsplit


@dataclass(frozen=True, slots=True)
class MesheryConfig:
    """Connection settings for one Meshery Server.

    The optional token is used for authenticated installations. Tokens are excluded from reprs and
    must be loaded from a secret manager or another protected runtime source.
    """

    base_url: str
    token: str | None = field(default=None, repr=False)
    provider: str = "Meshery"
    timeout: float = 10.0
    verify_tls: bool = True
    max_response_bytes: int = 2_097_152

    def __post_init__(self) -> None:
        parsed = urlsplit(self.base_url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("base_url must be an absolute HTTP(S) URL")
        if parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError("base_url must not contain credentials, query, or fragment")
        if self.token is not None and (
            not self.token or any(char in self.token for char in "\r\n;")
        ):
            raise ValueError("token must be non-empty and must not contain header separators")
        if not self.provider or any(char in self.provider for char in "\r\n;"):
            raise ValueError("provider must be non-empty and must not contain header separators")
        if not 0.05 <= self.timeout <= 120:
            raise ValueError("timeout must be between 0.05 and 120 seconds")
        if not 1_024 <= self.max_response_bytes <= 16_777_216:
            raise ValueError("max_response_bytes must be between 1 KiB and 16 MiB")

    @property
    def api_root(self) -> str:
        """Return the base URL with Meshery's API prefix appended."""
        return f"{self.base_url.rstrip('/')}/api"
