import os
import socket

import pytest


def test_network_is_blocked():
    with pytest.raises(RuntimeError, match="network blocked"):
        socket.create_connection(("127.0.0.1", 9))


def test_api_key_is_not_set():
    # Kept out of the assert, so that a failure doesn't print the environment.
    key_is_set = "GEMINI_API_KEY" in os.environ
    assert not key_is_set
