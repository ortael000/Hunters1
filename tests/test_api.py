import json
import os
import tempfile
import threading
import time
import unittest
from http.client import HTTPConnection

from src import db
from src.server import run


PAYLOAD = {
    "player_party": [
        {"id": "hero", "name": "Hero", "stats": {"hp": 100, "mana": 20, "attack": 15, "initiative": 20}, "skills": []}
    ],
    "enemies": [
        {"id": "gob", "name": "Gob", "stats": {"hp": 30, "mana": 0, "attack": 5, "initiative": 10}, "skills": []}
    ],
}


class TestCombatAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fd, path = tempfile.mkstemp(prefix="combat-test", suffix=".db")
        os.close(fd)
        db.DB_PATH = path
        cls.port = 8092
        cls.thread = threading.Thread(target=run, kwargs={"port": cls.port}, daemon=True)
        cls.thread.start()
        time.sleep(0.2)

    def request(self, method, path, payload=None):
        conn = HTTPConnection("127.0.0.1", self.port)
        body = json.dumps(payload).encode("utf-8") if payload is not None else None
        headers = {"Content-Type": "application/json"} if body else {}
        conn.request(method, path, body=body, headers=headers)
        resp = conn.getresponse()
        data = json.loads(resp.read().decode("utf-8"))
        conn.close()
        return resp.status, data

    def test_start_get_and_action(self):
        status, created = self.request("POST", "/combat/start", PAYLOAD)
        self.assertEqual(status, 201)
        combat_id = created["id"]

        status, fetched = self.request("GET", f"/combat/{combat_id}")
        self.assertEqual(status, 200)
        self.assertEqual(fetched["id"], combat_id)

        status, acted = self.request("POST", f"/combat/{combat_id}/action", {"type": "basic_attack", "target_id": "gob"})
        self.assertEqual(status, 200)
        self.assertIn("new_log_entries", acted)
        self.assertTrue(len(acted["new_log_entries"]) > 0)


if __name__ == "__main__":
    unittest.main()
