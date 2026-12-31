import unittest
from curriculum import DRILLS, SKILLS, correct, select_drills
class CurriculumTests(unittest.TestCase):
    def test_normalise(self): self.assertTrue(correct(" Not  Given. ","not given"))
    def test_wrong(self): self.assertFalse(correct("true","false"))
    def test_filter(self): self.assertTrue(all(d[0]=="grammar" for _,d in select_drills("grammar",{})))
    def test_priority(self): self.assertEqual(select_drills("all",{2:(3,0)})[0][0],2)
    def test_all(self): self.assertEqual(len(select_drills("all",{})),len(DRILLS))
    def test_skills(self): self.assertEqual(len(SKILLS),7)
