import unittest
from unittest.mock import patch, MagicMock
from tutor import prompt, MODES, config, ask, clean, TutorError
class TutorTests(unittest.TestCase):
    def test_modes(self):
        for mode in MODES: self.assertIn(mode,prompt(mode)["content"])
    def test_invalid_mode(self):
        with self.assertRaises(ValueError): prompt("bad")
    @patch.dict("os.environ",{},clear=True)
    def test_local(self): self.assertIn("localhost",config()[0])
    @patch.dict("os.environ",{"IELTS_URL":"https://example.com/v1/chat/completions"},clear=True)
    def test_cloud_blocked(self):
        with self.assertRaises(TutorError): config()
    @patch.dict("os.environ",{"IELTS_URL":"http://example.com","IELTS_ALLOW_CLOUD":"1"},clear=True)
    def test_http_blocked(self):
        with self.assertRaises(TutorError): config()
    @patch.dict("os.environ",{},clear=True)
    @patch("tutor.urllib.request.build_opener")
    def test_response(self,opener):
        opener.return_value.open.return_value.__enter__.return_value.read.return_value=b'{"choices":[{"message":{"content":"OK"}}]}'
        self.assertEqual(ask([]),"OK")
    @patch.dict("os.environ",{},clear=True)
    @patch("tutor.urllib.request.build_opener")
    def test_bad_response(self,opener):
        opener.return_value.open.return_value.__enter__.return_value.read.return_value=b'{}'
        with self.assertRaises(TutorError): ask([])
    def test_terminal_escape(self): self.assertNotIn(chr(27),clean(chr(27)+"[2J"))
