"""
Financial calculator suite providing commonly used financial computations.

All rates are expressed as decimals unless otherwise stated (e.g., 5% => 0.05).

You can use this library programmatically or via the CLI:

- Programmatic: from fin_calc import calculators as fc
- CLI: python -m fin_calc --help
"""

from . import calculators

__all__ = [
    "calculators",
]

__version__ = "0.1.0"
