"""
Price entity representing product pricing information.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any
from ..value_objects.money import Money

@dataclass
class Price:
    """Represents price information for a product at a store."""
    
    id: Optional[str] = None
    product_id: str = ""
    store_id: str = ""
    amount: Money = field(default_factory=lambda: Money(0.0))
    currency: str = "AED"
    timestamp: datetime = field(default_factory=datetime.now)
    availability: Optional[str] = None  # available, out_of_stock, limited
    unit_price: Optional[float] = None  # price per unit (kg, liter, etc.)
    unit_type: Optional[str] = None     # kg, liter, piece, etc.
    quantity: Optional[float] = None     # quantity available
    discount_percentage: Optional[float] = None
    promotion_end_date: Optional[datetime] = None
    source: Optional[str] = None          # data source
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate price data after initialization."""
        if not self.product_id or not self.product_id.strip():
            raise ValueError("Product ID cannot be empty")
        if not self.store_id or not self.store_id.strip():
            raise ValueError("Store ID cannot be empty")
        if not self.currency or not self.currency.strip():
            raise ValueError("Currency cannot be empty")
        
        # Validate discount percentage
        if self.discount_percentage is not None:
            if self.discount_percentage < 0 or self.discount_percentage > 100:
                raise ValueError("Discount percentage must be between 0 and 100")
    
    @property
    def price(self) -> float:
        """Get price as float."""
        return self.amount.to_float()
    
    def set_price(self, price: float, currency: str = "AED") -> None:
        """Set price."""
        self.amount = Money(price, currency)
        self.currency = currency
    
    def set_unit_price(self, unit_price: float, unit_type: str) -> None:
        """Set unit price."""
        self.unit_price = unit_price
        self.unit_type = unit_type
    
    def set_availability(self, availability: str) -> None:
        """Set availability status."""
        valid_statuses = ['available', 'out_of_stock', 'limited', 'discontinued']
        if availability not in valid_statuses:
            raise ValueError(f"Availability must be one of: {valid_statuses}")
        self.availability = availability
    
    def is_available(self) -> bool:
        """Check if product is available."""
        return self.availability in ['available', 'limited']
    
    def is_out_of_stock(self) -> bool:
        """Check if product is out of stock."""
        return self.availability == 'out_of_stock'
    
    def set_discount(self, percentage: float, end_date: Optional[datetime] = None) -> None:
        """Set discount information."""
        if percentage < 0 or percentage > 100:
            raise ValueError("Discount percentage must be between 0 and 100")
        
        self.discount_percentage = percentage
        self.promotion_end_date = end_date
    
    def is_on_promotion(self) -> bool:
        """Check if price is on promotion."""
        if self.discount_percentage is None:
            return False
        
        if self.promotion_end_date is None:
            return True
        
        return datetime.now() <= self.promotion_end_date
    
    def get_discounted_price(self) -> Money:
        """Get price after discount."""
        if not self.is_on_promotion() or self.discount_percentage is None:
            return self.amount
        
        discount_amount = self.amount.multiply(self.discount_percentage / 100)
        return self.amount.subtract(discount_amount)
    
    def get_price_per_unit(self) -> Optional[float]:
        """Get price per unit."""
        if self.unit_price is not None:
            return self.unit_price
        
        if self.unit_type and self.quantity and self.quantity > 0:
            return self.price / self.quantity
        
        return None
    
    def add_metadata(self, key: str, value: Any) -> None:
        """Add metadata to price."""
        self.metadata[key] = value
    
    def get_metadata(self, key: str, default: Any = None) -> Any:
        """Get metadata value."""
        return self.metadata.get(key, default)
    
    def is_expired_promotion(self) -> bool:
        """Check if promotion has expired."""
        if not self.promotion_end_date:
            return False
        
        return datetime.now() > self.promotion_end_date
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert price to dictionary."""
        return {
            'id': self.id,
            'product_id': self.product_id,
            'store_id': self.store_id,
            'amount': self.amount.to_dict(),
            'currency': self.currency,
            'timestamp': self.timestamp.isoformat(),
            'availability': self.availability,
            'unit_price': self.unit_price,
            'unit_type': self.unit_type,
            'quantity': self.quantity,
            'discount_percentage': self.discount_percentage,
            'promotion_end_date': self.promotion_end_date.isoformat() if self.promotion_end_date else None,
            'source': self.source,
            'metadata': self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Price':
        """Create price from dictionary."""
        timestamp = datetime.fromisoformat(data['timestamp']) if data.get('timestamp') else datetime.now()
        promotion_end_date = None
        if data.get('promotion_end_date'):
            promotion_end_date = datetime.fromisoformat(data['promotion_end_date'])
        
        amount = data.get('amount', {'amount': 0.0, 'currency': 'AED'})
        if isinstance(amount, dict):
            from ..value_objects.money import Money
            amount = Money.from_dict(amount)
        
        return cls(
            id=data.get('id'),
            product_id=data['product_id'],
            store_id=data['store_id'],
            amount=amount,
            currency=data.get('currency', 'AED'),
            timestamp=timestamp,
            availability=data.get('availability'),
            unit_price=data.get('unit_price'),
            unit_type=data.get('unit_type'),
            quantity=data.get('quantity'),
            discount_percentage=data.get('discount_percentage'),
            promotion_end_date=promotion_end_date,
            source=data.get('source'),
            metadata=data.get('metadata', {})
        )
    
    def __str__(self) -> str:
        """String representation of price."""
        price_str = str(self.amount)
        if self.is_on_promotion():
            discounted = self.get_discounted_price()
            price_str += f" (Sale: {discounted})"
        
        if self.availability:
            price_str += f" [{self.availability}]"
        
        return price_str
    
    def __eq__(self, other) -> bool:
        """Check equality based on ID."""
        if not isinstance(other, Price):
            return False
        return self.id == other.id if self.id and other.id else (
            self.product_id == other.product_id and 
            self.store_id == other.store_id and 
            self.timestamp == other.timestamp
        )
    
    def __hash__(self) -> int:
        """Hash based on unique fields."""
        return hash((self.product_id, self.store_id, self.timestamp))
