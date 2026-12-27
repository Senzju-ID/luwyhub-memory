import sys
import types
from unittest.mock import MagicMock

# Stub hermes_sdk untuk unit test
def create_hermes_sdk_stub():
    stub = types.ModuleType("hermes_sdk")
    stub.MemoryProvider = type("MemoryProvider", (), {})
    stub.SetupContext = type("SetupContext", (), {})
    return stub

if "hermes_sdk" not in sys.modules:
    sys.modules["hermes_sdk"] = create_hermes_sdk_stub()
