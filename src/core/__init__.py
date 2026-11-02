"""Deterministic RegisterGuard catalog and eligibility logic."""

from .alternatives import find_alternatives
from .academic_rules import (
    AcademicRules,
    AcademicRulesValidationError,
    PlacementExamRule,
    load_academic_rules,
)
from .catalog import CatalogValidationError, load_catalog, validate_catalog
from .checker import check_eligibility

__all__ = [
    "CatalogValidationError",
    "AcademicRules",
    "AcademicRulesValidationError",
    "PlacementExamRule",
    "check_eligibility",
    "find_alternatives",
    "load_academic_rules",
    "load_catalog",
    "validate_catalog",
]
