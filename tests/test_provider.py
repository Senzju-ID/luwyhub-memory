import pytest
from unittest.mock import AsyncMock, MagicMock
from provider import LuwyHubMemoryProvider

@pytest.mark.asyncio
async def test_prefetch_with_session():
    mock_ctx = MagicMock()
    mock_ctx.session.id = "test-session"
    
    provider = LuwyHubMemoryProvider("http://test.url")
    provider.client.get = AsyncMock(return_value=MagicMock(
        status_code=200, 
        json=lambda: [{"content": "hello"}]
    ))
    
    memories = await provider.prefetch(mock_ctx, "chat")
    assert memories == ["hello"]
    provider.client.get.assert_called_with(
        "/api/v1/memory/",
        params={"scope": "chat"},
        headers={"session-id": "test-session"}
    )
