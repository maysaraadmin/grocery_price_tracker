"""
Search command for searching product prices.
"""

from dataclasses import dataclass
from typing import List, Optional

try:
    from core.interfaces import SearchResult
except ImportError:
    # Fallback for when running standalone
    SearchResult = None

@dataclass
class SearchCommand:
    """Command for searching product prices."""
    
    item_name: str
    stores: Optional[List[str]] = None
    max_results: Optional[int] = None
    include_unavailable: bool = False
    sort_by_price: bool = True
    
    def __post_init__(self):
        """Validate command data."""
        if not self.item_name or not self.item_name.strip():
            raise ValueError("Item name cannot be empty")
    
    def validate(self) -> bool:
        """Validate command parameters."""
        return (
            bool(self.item_name and self.item_name.strip()) and
            (self.max_results is None or self.max_results > 0)
        )
    
    def to_dict(self) -> dict:
        """Convert command to dictionary."""
        return {
            'item_name': self.item_name.strip(),
            'stores': self.stores,
            'max_results': self.max_results,
            'include_unavailable': self.include_unavailable,
            'sort_by_price': self.sort_by_price
        }
