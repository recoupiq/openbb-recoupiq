import unittest

from openbb_recoupiq.client import company_status, normalize_company_number


class TestOpenBBRecoupIQ(unittest.TestCase):
    def test_normalize_company_number(self) -> None:
        self.assertEqual(normalize_company_number("445790"), "00445790")
        self.assertEqual(normalize_company_number("sc123456"), "SC123456")
        with self.assertRaises(ValueError):
            normalize_company_number("bad")

    def test_live_company_status_tesco(self) -> None:
        res = company_status("00445790")
        self.assertEqual(res.get("companyNumber"), "00445790")
        self.assertIn("TESCO", str(res.get("companyName", "")).upper())
        self.assertTrue(res.get("recordDate"))


if __name__ == "__main__":
    unittest.main()
