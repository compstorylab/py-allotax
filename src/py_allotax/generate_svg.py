"""Deprecated module, kept so pre-2.0 imports and scripts keep working.

Use `from py_allotax import allotaxonograph` instead.
"""

from py_allotax.allotaxonograph import generate_svg, main

__all__ = ["generate_svg"]

if __name__ == "__main__":
    main()
