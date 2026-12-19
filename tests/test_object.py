import unittest

from monkey.object import (
    String,
)

class TestObject(unittest.TestCase):
    def test_string_hash_key(self):
        hello1 = String("Hello World")
        hello2 = String("Hello World")
        diff1 = String("My name is johnny")
        diff2 = String("My name is johnny")

        self.assertEqual(hello1.hash_key(), hello2.hash_key())

        self.assertEqual(diff1.hash_key(), diff2.hash_key())

        self.assertNotEqual(hello1.hash_key(), diff1.hash_key())

if __name__ == "__main__":
    unittest.main()