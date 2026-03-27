# SBSTUnitTest

A professional test generation framework using search-based techniques.

## Features
- **Automated Test Generation**: Generates `pytest` test suites for Python classes.
- **Search-Based Algorithms**: Implements various search-based techniques (Genetic Algorithm, ABC, Ant Colony).
- **Efficiency**: Optimized to find high-coverage test cases.

## Usage
Run the generator using the following command:
```bash
python src/main.py --sut-file calculator.py --class-name Calculator
```

Tests are automatically saved to the `output/` directory.
