import unittest
from app import tools


class PhotoSpecsTest(unittest.TestCase):
    def verdicts(self, words):
        result = tools.check_utterance("kb-f7f4a6a6", words, context="주민등록증 재발급 제출 사진")
        return [c["verdict"] for c in result["claims"]]

    def test_correction_order(self):
        self.assertEqual(self.verdicts("두 장이요, 아 한 장이요."), ["contradicted", "supported"])

    def test_ordered_dimensions_and_units(self):
        for words, expected in [
            ("사진 규격은 가로 35mm 세로 45mm입니다.", "supported"),
            ("규격은 3.5cm×45mm입니다.", "supported"),
            ("가로 45mm 세로 35mm입니다.", "contradicted"),
            ("규격은 3.5×4.5입니다.", "unverifiable"),
        ]:
            with self.subTest(words=words):
                self.assertEqual(self.verdicts(words), [expected])
