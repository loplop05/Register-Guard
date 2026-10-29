"""Deterministic RegisterGuard catalog and eligibility logic."""

from .alternatives import find_alternatives
from .catalog import CatalogValidationError, load_catalog, validate_catalog
from .checker import check_eligibility

__all__ = [
    "CatalogValidationError",
    "check_eligibility",
    "find_alternatives",
    "load_catalog",
    "validate_catalog",
]
