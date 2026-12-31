import unittest
from tutor import prompt, MODES
class TutorTests(unittest.TestCase):
    def test_modes(self):
        for mode in MODES:
            self.assertIn(mode,prompt(mode)["content"])
    def test_role(self):
        self.assertEqual(prompt("reading")["role"],"system")
if __name__=="__main__": unittest.main()
