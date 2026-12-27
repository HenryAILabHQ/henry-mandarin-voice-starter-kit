import io
import json
import unittest
from email.message import Message
from pathlib import Path
from unittest.mock import Mock
from urllib.error import HTTPError
import henry


class TestKit(unittest.TestCase):
    def test_split(self):
        self.assertEqual(henry.chunks("甲。乙，丙丁", 4), ["甲。", "乙，丙丁"])

    def test_long(self):
        text = "甲😀乙" * 1200
        parts = henry.chunks(text)
        self.assertEqual("".join(parts), text)
        self.assertLessEqual(max(map(len, parts)), 800)

    def test_empty(self):
        self.assertRaises(ValueError, henry.chunks, "  \n")
        self.assertRaises(ValueError, henry.chunks, "abc", 0)

    def test_request(self):
        response = io.BytesIO(b"ID3sample")
        response.status = 200
        response.headers = Message()
        response.headers["Content-Type"] = "audio/mpeg"
        send = Mock(return_value=response)
        self.assertEqual(henry.synthesize("中文", "dummy", send), b"ID3sample")
        req = send.call_args.args[0]
        self.assertIn(henry.VOICE, req.full_url)
        self.assertEqual(req.get_header("Xi-api-key"), "dummy")
        self.assertEqual(json.loads(req.data), {"text": "中文", "model_id": "eleven_v4"})

    def test_error_no_retry(self):
        send = Mock(side_effect=HTTPError(henry.URL, 429, "limited", {}, None))
        with self.assertRaisesRegex(ValueError, "429"):
            henry.synthesize("你好", "dummy", send)
        send.assert_called_once()

    def test_bad_audio(self):
        for mime, data in [("text/html", b"error"), ("audio/mpeg", b"")]:
            response = io.BytesIO(data)
            response.status = 200
            response.headers = Message()
            response.headers["Content-Type"] = mime
            self.assertRaises(ValueError, henry.synthesize, "测试", "dummy", Mock(return_value=response))

    def test_agent(self):
        root = Path(__file__).resolve().parents[1] / "agent"
        cfg = json.loads((root / "support.json").read_text(encoding="utf-8"))
        self.assertTrue(cfg["platform_settings"]["auth"]["enable_auth"])
        self.assertFalse(cfg["platform_settings"]["privacy"]["record_voice"])
        self.assertEqual(cfg["conversation_config"]["tts"]["voice_id"], henry.VOICE)
        self.assertEqual(len(json.loads((root / "scenarios.json").read_text(encoding="utf-8"))), 8)
