"""Tests for per-user persistent SQLite shadowing recordings in storage.py and main.py."""

from __future__ import annotations

import base64
import os
from pathlib import Path
import sys
import tempfile
import unittest

from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import main  # noqa: E402
import storage  # noqa: E402


def _b64(text: str) -> str:
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


class TestRecordingsPersistence(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmpdir.name) / "test_rde.sqlite3"
        self._prev_db_env = os.environ.get("RDE_DB_PATH")
        os.environ["RDE_DB_PATH"] = str(self.db_path)
        storage.init_db(bootstrap_users=("alice", "bob"), db_path=self.db_path)

    def tearDown(self) -> None:
        if self._prev_db_env is None:
            os.environ.pop("RDE_DB_PATH", None)
        else:
            os.environ["RDE_DB_PATH"] = self._prev_db_env
        self._tmpdir.cleanup()

    def test_storage_round_trip_upsert_and_user_isolation(self) -> None:
        alice = storage.authenticate_username("alice", db_path=self.db_path)
        bob = storage.authenticate_username("bob", db_path=self.db_path)
        assert alice and bob

        sentence = "His presence always brings a warm, comforting feeling."
        self.assertIsNone(storage.get_user_recording(alice["id"], sentence, db_path=self.db_path))

        storage.save_user_recording(
            alice["id"], sentence, b"RIFFtake1", "audio/wav", 3.45, db_path=self.db_path
        )
        self.assertEqual(
            storage.get_user_recording(alice["id"], sentence, db_path=self.db_path),
            (b"RIFFtake1", "audio/wav", 3.45),
        )
        # Isolated per user
        self.assertIsNone(storage.get_user_recording(bob["id"], sentence, db_path=self.db_path))

        # Upsert enforces 0 or 1 recording per sentence per user
        storage.save_user_recording(
            alice["id"], sentence, b"RIFFtake2", "audio/wav", 4.12, db_path=self.db_path
        )
        self.assertEqual(
            storage.get_user_recording(alice["id"], sentence, db_path=self.db_path),
            (b"RIFFtake2", "audio/wav", 4.12),
        )

        # Delete user cascades their recordings
        self.assertTrue(storage.delete_user("alice", db_path=self.db_path))
        self.assertIsNone(storage.get_user_recording(alice["id"], sentence, db_path=self.db_path))

    def test_recordings_endpoints_auth_upload_fetch_overwrite_delete(self) -> None:
        alice = storage.authenticate_username("alice", db_path=self.db_path)
        bob = storage.authenticate_username("bob", db_path=self.db_path)
        assert alice and bob
        alice_token = storage.create_session(alice["id"], db_path=self.db_path)
        bob_token = storage.create_session(bob["id"], db_path=self.db_path)

        sentence = "Yesterday, we walked home together — and he made me blush!"

        client = TestClient(main.app)
        # Unauthenticated request rejected
        r_unauth = client.post("/api/recordings/fetch", json={"text": sentence})
        self.assertEqual(r_unauth.status_code, 401)

        # Authenticated empty fetch returns 204
        client.cookies.set(main.SESSION_COOKIE_NAME, alice_token)
        r_empty = client.post("/api/recordings/fetch", json={"text": sentence})
        self.assertEqual(r_empty.status_code, 204)

        # Upload recording #1
        take1 = b"RIFF\x00\x00\x00\x00WAVEfmt take1"
        r_put1 = client.put(
            "/api/recordings",
            content=take1,
            headers={
                "Content-Type": "audio/wav",
                "X-Sentence-Text-B64": _b64(sentence),
                "X-Recording-Duration": "3.75",
            },
        )
        self.assertEqual(r_put1.status_code, 200)
        self.assertTrue(r_put1.json()["ok"])

        # Fetch returns take1
        r_get1 = client.post("/api/recordings/fetch", json={"text": sentence})
        self.assertEqual(r_get1.status_code, 200)
        self.assertEqual(r_get1.content, take1)
        self.assertEqual(r_get1.headers.get("X-Recording-Duration"), "3.750")

        # Bob does not see Alice recording
        bob_client = TestClient(main.app)
        bob_client.cookies.set(main.SESSION_COOKIE_NAME, bob_token)
        r_bob = bob_client.post("/api/recordings/fetch", json={"text": sentence})
        self.assertEqual(r_bob.status_code, 204)

        # Overwrite with recording #2
        take2 = b"RIFF\x00\x00\x00\x00WAVEfmt take2-updated"
        r_put2 = client.put(
            "/api/recordings",
            content=take2,
            headers={
                "Content-Type": "audio/wav",
                "X-Sentence-Text-B64": _b64(sentence),
                "X-Recording-Duration": "4.20",
            },
        )
        self.assertEqual(r_put2.status_code, 200)
        r_get2 = client.post("/api/recordings/fetch", json={"text": sentence})
        self.assertEqual(r_get2.status_code, 200)
        self.assertEqual(r_get2.content, take2)
        self.assertEqual(r_get2.headers.get("X-Recording-Duration"), "4.200")

        # Delete recording
        r_del = client.request("DELETE", "/api/recordings", json={"text": sentence})
        self.assertEqual(r_del.status_code, 200)
        self.assertTrue(r_del.json()["deleted"])
        r_after = client.post("/api/recordings/fetch", json={"text": sentence})
        self.assertEqual(r_after.status_code, 204)


if __name__ == "__main__":
    unittest.main()
