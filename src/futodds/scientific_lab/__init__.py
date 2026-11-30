"""OpenRouter Multi-AI Scientific Lab (consultants only).

This package is used exclusively to research and document mathematical
and scientific definitions. It must never be imported by FUTODDS
runtime prediction, training, probability-generation, or daily-update
modules. Default mode is dry-run; paid calls are fail-closed behind an
explicit gate and a hard USD spending cap.
"""

from futodds.scientific_lab.budget import BudgetExceededError, BudgetGuard
from futodds.scientific_lab.cache import ResponseCache
from futodds.scientific_lab.catalog import OpenRouterCatalog, RoutingTable
from futodds.scientific_lab.client import OpenRouterLabClient

__all__ = [
    "BudgetExceededError",
    "BudgetGuard",
    "OpenRouterCatalog",
    "OpenRouterLabClient",
    "ResponseCache",
    "RoutingTable",
]
