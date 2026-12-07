from unittest import TestCase
import day05


class Test(TestCase):
    def test_press_a(self):
        self.assertEqual(day05.press_A(0, 8), 8)
        self.assertEqual(day05.press_A(8, 8), 88)

    def test_press_star_a(self):
        self.assertEqual(day05.press_star_A(0, 8), 0)
        self.assertEqual(day05.press_star_A(8, 8), 64)

    def test_press_delety_by_a(self):
        self.assertEqual(day05.press_delety_by_A(0, 8), 0)
        self.assertEqual(day05.press_delety_by_A(118, 7), 16)
        self.assertEqual(day05.press_delety_by_A(16, 7), 2)

    def test_press_change_a_to_b(self):
        self.assertEqual(day05.press_change_A_to_B(101, 1, 8), 808)
        self.assertEqual(day05.press_change_A_to_B(0, 0, 8), 8)

    def test_press_oct(self):
        self.assertEqual(day05.press_oct(123), 173)
        self.assertEqual(day05.press_oct(173), 255)

    def test_press_bksp(self):
        self.assertEqual(day05.press_bksp(26), 2)
        self.assertEqual(day05.press_bksp(2), 0)
