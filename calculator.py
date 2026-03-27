class Calculator:
    def __init__(self):
        self.result = 0

    def add(self, num):
        self.result += num
        return self.result

    def subtract(self, num):
        self.result -= num
        return self.result

    def multiply(self, num):
        self.result *= num
        return self.result
    def divide(self, num):
        if num == 0:
            raise ValueError("Cannot divide by zero")
        self.result /= num
        return self.result
    def clear(self):
        self.result = 0
        return self.result

    def adjust_with_threshold(self, delta, threshold):
        if delta > threshold:
            self.result += delta
        elif delta == threshold:
            self.result += 1
        else:
            self.result -= abs(delta)

        if self.result > 100:
            self.result = 100
        elif self.result < -100:
            self.result = -100
        return self.result

    def guarded_divide(self, numerator, denominator, clamp):
        if denominator == 0:
            raise ValueError("Denominator cannot be zero")

        ratio = numerator / denominator
        if clamp and ratio > 10:
            ratio = 10
        elif clamp and ratio < -10:
            ratio = -10

        if ratio > 0:
            self.result += ratio
        elif ratio < 0:
            self.result -= abs(ratio)
        else:
            self.result = 0
        return self.result

    def apply_window(self, value, lower, upper):
        if lower > upper:
            raise ValueError("lower cannot be greater than upper")

        if value < lower:
            self.result = lower
        elif value > upper:
            self.result = upper
        else:
            self.result = value

        if self.result % 2 == 0:
            self.result += 2
        else:
            self.result -= 1
        return self.result

if __name__ == "__main__":
    calculator = Calculator()

    print(calculator.add(5))        # Output: 5
    print(calculator.subtract(2))   # Output: 3
    print(calculator.multiply(4))   # Output: 12
    print(calculator.divide(2))     # Output: 6.0
    print(calculator.clear())       # Output: 0
    print(calculator.adjust_with_threshold(15, 10))  # Output: 15
    print(calculator.guarded_divide(100, 4, True))   # Output: 25.0
    print(calculator.apply_window(13, 0, 10))        # Output: 12
    



