"""
Price query for retrieving price information.
"""

from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta

@dataclass
class PriceQuery:
    """Query for retrieving price information."""
    
    product_id: Optional[str] = None
    store_id: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    availability: Optional[str] = None
    limit: Optional[int] = None
    offset: Optional[int] = 0
    
    def __post_init__(self):
        """Validate query parameters."""
        if self.min_price is not None and self.max_price is not None:
            if self.min_price > self.max_price:
                raise ValueError("min_price cannot be greater than max_price")
        
        if self.start_date and self.end_date:
            if self.start_date > self.end_date:
                raise ValueError("start_date cannot be after end_date")
    
    def with_date_range(self, days: int) -> 'PriceQuery':
        """Add date range for last N days."""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        return PriceQuery(
            product_id=self.product_id,
            store_id=self.store_id,
            min_price=self.min_price,
            max_price=self.max_price,
            start_date=start_date,
            end_date=end_date,
            availability=self.availability,
            limit=self.limit,
            offset=self.offset
        )
    
    def with_price_range(self, min_price: float, max_price: float) -> 'PriceQuery':
        """Add price range filter."""
        return PriceQuery(
            product_id=self.product_id,
            store_id=self.store_id,
            min_price=min_price,
            max_price=max_price,
            start_date=self.start_date,
            end_date=self.end_date,
            availability=self.availability,
            limit=self.limit,
            offset=self.offset
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert query to dictionary."""
        result = {}
        
        if self.product_id:
            result['product_id'] = self.product_id
        if self.store_id:
            result['store_id'] = self.store_id
        if self.min_price is not None:
            result['min_price'] = self.min_price
        if self.max_price is not None:
            result['max_price'] = self.max_price
        if self.start_date:
            result['start_date'] = self.start_date.isoformat()
        if self.end_date:
            result['end_date'] = self.end_date.isoformat()
        if self.availability:
            result['availability'] = self.availability
        if self.limit:
            result['limit'] = self.limit
        if self.offset:
            result['offset'] = self.offset
        
        return result
    
    def has_filters(self) -> bool:
        """Check if query has any filters."""
        return any([
            self.product_id,
            self.store_id,
            self.min_price is not None,
            self.max_price is not None,
            self.start_date,
            self.end_date,
            self.availability
        ])
