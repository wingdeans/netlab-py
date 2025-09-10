from typing import Any, Protocol


class ClientProtocol(Protocol):
    _server_version: str

    async def call(self, method: str, **kwargs: Any) -> Any: ...
