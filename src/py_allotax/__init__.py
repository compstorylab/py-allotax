"""py-allotax: allotaxonographs and rank-turbulence divergence in Python."""

from py_allotax.allotaxonograph import allotaxonograph
# Import via the submodule so `py_allotax.generate_svg` stays the function: a
# later first import of the submodule would rebind the name to the module.
from py_allotax.generate_svg import generate_svg
from py_allotax.utils import as_system

__all__ = [
    "allotaxonograph",
    "as_system",
    "generate_svg",  # deprecated alias
]
