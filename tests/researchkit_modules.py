"""Find out which part of ResearchKit is installed.

Version 0.1.0 contains the manifests and the paired comparison. Protocols, scores and study
plans follow in a later version, so their tests need a check of the module itself.
"""

from importlib.util import find_spec


def has_module(name: str) -> bool:
    """Tell whether a module such as `bb_contracts.studies` can be imported."""
    package = name.partition(".")[0]
    return find_spec(package) is not None and find_spec(name) is not None
