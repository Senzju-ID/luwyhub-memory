"""LuwyHub Memory Provider Plugin."""
try:
    from .provider import register
except ImportError:
    from provider import register

__all__ = ["register"]
