import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
import sys
import os

# Import asli dari provider (PYTHONPATH harus sudah menyertakan agent)
from provider import LuwyHubMemoryProvider

@pytest.mark.asyncio
async def test_prefetch_with_session():
    provider = LuwyHubMemoryProvider("http://test.url")
    # Mock _get_client to return a mock client
    mock_client = AsyncMock()
    provider._client = mock_client
    
    # Test _async_prefetch directly to avoid nested loop issues with asyncio.run
    mock_client.get.return_value = MagicMock(
        status_code=200, 
        json=lambda: [{"content": "memory 1"}, {"content": "memory 2"}]
    )
    mock_client.get.return_value.raise_for_status = MagicMock()
    
    memories = await provider._async_prefetch("search query", "test-session")
    assert memories == "memory 1\nmemory 2"
    mock_client.get.assert_called()

@pytest.mark.asyncio
async def test_sync_turn():
    provider = LuwyHubMemoryProvider("http://test.url")
    provider.initialize("test-session")
    
    # Mock _async_sync_turn
    with patch.object(LuwyHubMemoryProvider, '_async_sync_turn', new_callable=AsyncMock) as mock_async_sync:
        provider.sync_turn("hello", "hi", session_id="test-session")
        # Give a small sleep to allow the background task to be created
        await asyncio.sleep(0.1)
        mock_async_sync.assert_called_with("test-session", "hello", "hi")

@pytest.mark.asyncio
async def test_is_available():
    provider = LuwyHubMemoryProvider()
    assert provider.is_available() is True
    assert provider.name == "luwyhub-memory"
