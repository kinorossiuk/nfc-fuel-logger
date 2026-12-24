import unittest
from urllib.parse import parse_qs, urlsplit

from fuel import nfc_link, parse_message, resolve_mileage


class FuelTests(unittest.TestCase):
    def test_nfc_url_prefills_only_command(self):
        url = urlsplit(nfc_link("@example_fuel_bot"))
        self.assertEqual(
            (url.scheme, url.netloc, url.path), ("https", "t.me", "/example_fuel_bot")
        )
        self.assertEqual(parse_qs(url.query), {"text": ["주유완료"]})

    def test_invalid_bot_name(self):
        for name in ("", "example_bot?start=x", "example/bot", "123:abc"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                nfc_link(name)

    def test_only_fuel_command_with_one_reading(self):
        for message in (
            "주유완료",
            "엔진오일 0123",
            "주유완료 123",
            "주유완료 -001",
            "주유완료 00012",
            "주유완료 1000 2000",
            "주유완료 12km",
        ):
            with self.subTest(message=message), self.assertRaises(ValueError):
                parse_message(message)

    def test_same_range(self):
        self.assertEqual(resolve_mileage("2120", 41_700), 42_120)

    def test_leading_zero_at_rollover(self):
        digits = parse_message("주유완료 0320")
        self.assertEqual(digits, "0320")
        self.assertEqual(resolve_mileage(digits, 49_850), 50_320)

    def test_exact_rollover(self):
        self.assertEqual(resolve_mileage("0000", 49_850), 50_000)

    def test_equal_reading(self):
        self.assertEqual(resolve_mileage("9850", 49_850), 49_850)

    def test_advance_limit(self):
        self.assertEqual(resolve_mileage("1850", 49_850), 51_850)
        with self.assertRaises(ValueError):
            resolve_mileage("1851", 49_850)

    def test_one_digit_typo_would_add_almost_ten_thousand(self):
        with self.assertRaises(ValueError):
            resolve_mileage("9849", 49_850)

    def test_shorthand_needs_valid_baseline(self):
        for previous in (None, 9_999, "unknown", -1):
            with self.subTest(previous=previous), self.assertRaises(ValueError):
                resolve_mileage("0123", previous)

    def test_full_reading_for_initial_and_long_trips(self):
        self.assertEqual(resolve_mileage("49850", None), 49_850)
        self.assertEqual(resolve_mileage("53900", 49_850), 53_900)
        with self.assertRaises(ValueError):
            resolve_mileage("49849", 49_850)


if __name__ == "__main__":
    unittest.main()
