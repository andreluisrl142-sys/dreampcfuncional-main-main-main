import unittest
from pathlib import Path


CHATBOT_PATH = Path(__file__).resolve().parent.parent / "FRONT_END" / "chatbot.html"


class ChatInputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = CHATBOT_PATH.read_text(encoding="utf-8")

    def test_message_field_is_a_multiline_textarea(self):
        self.assertIn('<textarea class="chat-input" id="chatInput" rows="1"', self.page)
        self.assertNotIn('<input type="text" class="chat-input" id="chatInput"', self.page)

    def test_textarea_grows_until_the_configured_height_limit(self):
        self.assertIn("const CHAT_INPUT_MAX_HEIGHT = 144;", self.page)
        self.assertIn("chatInput.scrollHeight", self.page)
        self.assertIn("chatInput.addEventListener('input', resizeChatInput);", self.page)
        self.assertIn("max-height: 144px;", self.page)

    def test_enter_sends_and_shift_enter_keeps_a_new_line(self):
        self.assertIn("chatInput.addEventListener('keydown'", self.page)
        self.assertIn("e.key === 'Enter' && !e.shiftKey", self.page)
        self.assertIn("e.preventDefault();", self.page)

    def test_chat_copy_matches_technical_consultant_scope(self):
        self.assertIn("MYDREAMPC TECHNICAL CONSULTANT", self.page)
        self.assertIn("Type your technical question about PC building", self.page)
        self.assertNotIn("formatNeweggProducts", self.page)
        self.assertNotIn("lastHardwareQuery", self.page)


if __name__ == "__main__":
    unittest.main()
