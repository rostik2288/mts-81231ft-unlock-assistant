import unittest

from src.unlock_assistant import normalize_private_device_url, validate_imei


class ImeiTests(unittest.TestCase):
    def test_valid_imei(self):
        self.assertEqual(validate_imei("490154203237518")[0], True)

    def test_invalid_checksum(self):
        self.assertEqual(validate_imei("490154203237519")[0], False)

    def test_wrong_length(self):
        self.assertEqual(validate_imei("12345")[0], False)

    def test_letters_are_rejected(self):
        self.assertEqual(validate_imei("IMEI-490154203237518")[0], False)

    def test_spaces_are_ignored(self):
        self.assertEqual(validate_imei("490 154 203 237 518")[0], True)


class AddressTests(unittest.TestCase):
    def test_default_private_ip(self):
        self.assertEqual(normalize_private_device_url("192.168.1.1"), ("http://192.168.1.1", None))

    def test_custom_private_port(self):
        self.assertEqual(normalize_private_device_url("http://192.168.0.1:8080"), ("http://192.168.0.1:8080", None))

    def test_public_ip_is_rejected(self):
        url, error = normalize_private_device_url("8.8.8.8")
        self.assertIsNone(url)
        self.assertIsNotNone(error)

    def test_non_http_is_rejected(self):
        url, error = normalize_private_device_url("https://192.168.1.1")
        self.assertIsNone(url)
        self.assertIsNotNone(error)

    def test_paths_are_rejected(self):
        url, error = normalize_private_device_url("192.168.1.1/admin")
        self.assertIsNone(url)
        self.assertIsNotNone(error)


if __name__ == "__main__":
    unittest.main()
