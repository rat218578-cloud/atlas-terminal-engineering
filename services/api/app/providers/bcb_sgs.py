"""Compatibility import; canonical implementation is bcb_odata."""
from .bcb_odata import ProviderError, fetch_sgs_series, search_sgs_catalog
__all__ = ["ProviderError", "fetch_sgs_series", "search_sgs_catalog"]
