import unittest
from calculator import Calculator

class TestCalculator(unittest.TestCase):

    def setUp(self):
        """Set up a new Calculator instance before each test."""
        self.calculator = Calculator()

    def test_add(self):
        """Test the add method."""
        self.assertEqual(self.calculator.add(5), 5)
        self.assertEqual(self.calculator.add(3), 8)
        self.assertEqual(self.calculator.add(-2), 6)

    def test_subtract(self):
        """Test the subtract method."""
        self.calculator.add(10)
        self.assertEqual(self.calculator.subtract(5), 5)
        self.assertEqual(self.calculator.subtract(2), 3)
        self.assertEqual(self.calculator.subtract(-1), 4)

    def test_multiply(self):
        """Test the multiply method."""
        self.calculator.add(5)
        self.assertEqual(self.calculator.multiply(3), 15)
        self.assertEqual(self.calculator.multiply(0), 0)
        self.calculator.add(2) # Start from a non-zero value
        self.assertEqual(self.calculator.multiply(-4), -8)

    def test_divide(self):
        """Test the divide method."""
        self.calculator.add(10)
        self.assertEqual(self.calculator.divide(2), 5)
        self.assertEqual(self.calculator.divide(2.5), 2)
        
        # Test for division by zero
        with self.assertRaises(ValueError):
            self.calculator.divide(0)

    def test_clear(self):
        """Test the clear method."""
        self.calculator.add(100)
        self.assertEqual(self.calculator.clear(), 0)
        self.assertEqual(self.calculator.result, 0)

if __name__ == '__main__':
    unittest.main()
