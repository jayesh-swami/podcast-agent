"""Gnani TTS against a small WebSocket server that answers like theirs."""

import base64
import json
import threading

import pytest
from websockets.exceptions import ConnectionClosed
from websockets.sync.server import serve

from podcast_agent.tts.synthesizers import gnani


def audio(data: bytes) -> dict:
    return {"type": "audio", "data": {"audio": base64.b64encode(data).decode()}}


@pytest.fixture
def answer(monkeypatch):
    """answer(*messages) -> a server that sends these for any text, then hangs up. Returns
    the list of requests it gets."""
    servers = []

    def start(*messages: dict) -> list[dict]:
        requests = []

        def on_connect(socket):
            requests.append(json.loads(socket.recv()))
            for message in messages:
                socket.send(json.dumps(message))

        server = serve(on_connect, "localhost", 0)
        servers.append(server)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        monkeypatch.setattr(gnani, "URL", f"ws://localhost:{server.socket.getsockname()[1]}")
        return requests

    yield start
    for server in servers:
        server.shutdown()


def synthesize() -> bytes:
    return gnani.GnaniSynthesizer("a key", "Sunaina").synthesize("Hello.")


def test_audio_is_joined_in_order(answer):
    requests = answer({"type": "start"}, audio(b"one "), audio(b"two"), {"type": "complete"})
    assert synthesize() == b"one two"
    assert requests[0]["text"] == "Hello."


def test_error_from_gnani_is_raised(answer):
    answer({"type": "start"}, audio(b"one"), {"type": "error", "message": "no such voice"})
    with pytest.raises(gnani.TtsError, match="no such voice"):
        synthesize()


def test_connection_lost_halfway_is_an_error(answer):
    answer({"type": "start"}, audio(b"one"))  # not complete: half an episode isn't stored
    with pytest.raises(ConnectionClosed):
        synthesize()
