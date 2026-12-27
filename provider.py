"""LuwyHub Memory Provider - Hermes Plugin."""

import logging
import httpx
from typing import Any, List, Optional
from hermes_sdk import MemoryProvider, SetupContext

logger = logging.getLogger(__name__)

class LuwyHubMemoryProvider(MemoryProvider):
    """Memory Provider untuk LuwyHub Core."""

    def __init__(self, core_url: str):
        self.core_url = core_url.rstrip("/")
        # Inisialisasi client dalam lifecycle provider
        self.client = httpx.AsyncClient(base_url=self.core_url, timeout=5.0)

    async def prefetch(self, ctx: Any, scope: str) -> List[str]:
        """Tarik memori dari Core API."""
        session = getattr(ctx, "session", None)
        session_id = getattr(session, "id", None) if session else None
        if not session_id:
            logger.warning("No session_id in context, skipping memory prefetch")
            return []
            
        try:
            resp = await self.client.get(
                "/api/v1/memory/",
                params={"scope": scope},
                headers={"session-id": session_id}
            )
            resp.raise_for_status()
            data = resp.json()
            if isinstance(data, list):
                return [m.get("content", "") for m in data if isinstance(m, dict) and "content" in m]
            return []
        except Exception as e:
            logger.error(f"Failed to prefetch memories: {e}")
            return []

    async def sync_turn(self, ctx: Any, scope: str, content: str) -> None:
        """Simpan memori baru ke Core API."""
        session = getattr(ctx, "session", None)
        session_id = getattr(session, "id", None) if session else None
        if not session_id:
            logger.error("Cannot sync memory: no session_id")
            return
            
        try:
            resp = await self.client.post(
                "/api/v1/memory/",
                json={"content": content, "scope": scope},
                headers={"session-id": session_id}
            )
            resp.raise_for_status()
        except Exception as e:
            logger.error(f"Failed to sync memory turn: {e}")

    async def close(self) -> None:
        """Cleanup lifecycle."""
        await self.client.aclose()

def register(ctx: SetupContext):
    """Pendaftaran provider ke runtime Hermes."""
    core_url = ctx.services.secrets.get("LUWYHUB_CORE_URL", "http://127.0.0.1:30223")
    provider = LuwyHubMemoryProvider(core_url)
    ctx.register_memory_provider(provider)
