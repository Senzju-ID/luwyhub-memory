"""LuwyHub Memory Provider - Hermes Plugin v1.1.1 Compatible."""

import logging
import httpx
import asyncio
from typing import Any, List, Optional, Dict
from agent.memory_provider import MemoryProvider, RecallStatus
from hermes_sdk import SetupContext

logger = logging.getLogger(__name__)

class LuwyHubMemoryProvider(MemoryProvider):
    """Memory Provider untuk LuwyHub Core."""

    def __init__(self, core_url: str = "http://127.0.0.1:30223"):
        self.core_url = core_url.rstrip("/")
        self._client: Optional[httpx.AsyncClient] = None
        self._initialized = False

    @property
    def name(self) -> str:
        return "luwyhub-memory"

    def is_available(self) -> bool:
        """Selalu tersedia jika dikonfigurasi."""
        return True

    def initialize(self, session_id: str, **kwargs) -> None:
        """Inisialisasi provider di startup agen."""
        # Note: httpx.AsyncClient butuh loop yang sedang berjalan jika dipanggil async,
        # tapi initialize di Hermes seringkali synchronous. 
        # Kita akan inisialisasi client secara lazy jika diperlukan.
        self._session_id = session_id
        self._hermes_home = kwargs.get("hermes_home")
        self._initialized = True
        logger.info(f"LuwyHub Memory Provider initialized for session {session_id}")

    def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(base_url=self.core_url, timeout=5.0)
        return self._client

    def get_tool_schemas(self) -> list[dict[str, Any]]:
        """Provider ini tidak mengekspos tool tambahan secara default."""
        return []

    def prefetch(self, query: str, *, session_id: str = "") -> str:
        """
        Tarik memori dari Core API. 
        Hermes v1.1.1 mengharapkan return string (formatted recall context).
        """
        sid = session_id or getattr(self, "_session_id", "")
        if not sid:
            return ""

        try:
            # Karena prefetch dipanggil sync oleh MemoryManager tapi kita butuh async untuk HTTP,
            # kita gunakan loop yang ada atau run_until_complete jika aman.
            # Namun, prefetch() di Hermes harus FAST.
            return asyncio.run(self._async_prefetch(query, sid))
        except Exception as e:
            logger.error(f"Failed to prefetch memories: {e}")
            return ""

    async def _async_prefetch(self, query: str, session_id: str) -> str:
        client = self._get_client()
        try:
            resp = await client.get(
                "/api/v1/memory/",
                params={"scope": "conversation", "query": query},
                headers={"session-id": session_id}
            )
            resp.raise_for_status()
            data = resp.json()
            if isinstance(data, list):
                memories = [m.get("content", "") for m in data if isinstance(m, dict) and "content" in m]
                return "\n".join(memories) if memories else ""
            return ""
        except Exception as e:
            logger.debug(f"Async prefetch failed: {e}")
            return ""

    def sync_turn(
        self, user_content: str, assistant_content: str, *,
        session_id: str = "", messages: Optional[list[dict[str, Any]]] = None,
        turn_author: Optional[dict[str, Any]] = None,
    ) -> None:
        """Simpan turn percakapan ke Core."""
        sid = session_id or getattr(self, "_session_id", "")
        if not sid:
            return

        # Jalankan di background agar tidak memblokir turn
        asyncio.create_task(self._async_sync_turn(sid, user_content, assistant_content))

    async def _async_sync_turn(self, session_id: str, user: str, assistant: str) -> None:
        client = self._get_client()
        content = f"User: {user}\nAssistant: {assistant}"
        try:
            resp = await client.post(
                "/api/v1/memory/",
                json={"content": content, "scope": "conversation"},
                headers={"session-id": session_id}
            )
            resp.raise_for_status()
        except Exception as e:
            logger.error(f"Failed to sync memory turn: {e}")

    def shutdown(self) -> None:
        """Clean up."""
        if self._client:
            # Shutdown biasanya sync di Hermes v1.1.1, sulit untuk aclose() secara elegan
            # jika loop sudah berhenti. Kita biarkan GC menangani jika perlu.
            pass

def register(ctx: SetupContext):
    """Pendaftaran provider ke runtime Hermes."""
    # Ambil URL dari environment LUWYHUB_CORE_URL
    import os
    core_url = os.environ.get("LUWYHUB_CORE_URL", "http://127.0.0.1:30223")
    
    if "LUWYHUB_CORE_URL" not in os.environ:
        logger.warning("LUWYHUB_CORE_URL not found in environment, using default: http://127.0.0.1:30223")
    
    provider = LuwyHubMemoryProvider(core_url)
    ctx.register_memory_provider(provider)
