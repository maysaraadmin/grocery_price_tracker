"""
Money value object representing monetary values.
"""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Union

@dataclass(frozen=True)
class Money:
    """Immutable money value object."""
    
    amount: Decimal
    currency: str = "AED"
    
    def __post_init__(self):
        """Validate money data after initialization."""
        if not isinstance(self.amount, Decimal):
            object.__setattr__(self, 'amount', Decimal(str(self.amount)))
        
        if self.amount < 0:
            raise ValueError("Amount cannot be negative")
        
        if not self.currency or not self.currency.strip():
            raise ValueError("Currency cannot be empty")
        
        # Round to 2 decimal places for currency
        rounded_amount = self.amount.quantize(Decimal('0.01'))
        object.__setattr__(self, 'amount', rounded_amount)
    
    @classmethod
    def from_float(cls, amount: float, currency: str = "AED") -> 'Money':
        """Create Money from float."""
        return cls(Decimal(str(amount)), currency)
    
    @classmethod
    def from_string(cls, amount_str: str, currency: str = "AED") -> 'Money':
        """Create Money from string."""
        try:
            amount = Decimal(amount_str.replace(',', '').strip())
            return cls(amount, currency)
        except (InvalidOperation, ValueError):
            raise ValueError(f"Invalid amount: {amount_str}")
    
    @classmethod
    def zero(cls, currency: str = "AED") -> 'Money':
        """Create zero Money."""
        return cls(Decimal('0.00'), currency)
    
    def add(self, other: 'Money') -> 'Money':
        """Add two Money objects."""
        if self.currency != other.currency:
            raise ValueError("Cannot add Money with different currencies")
        return Money(self.amount + other.amount, self.currency)
    
    def subtract(self, other: 'Money') -> 'Money':
        """Subtract two Money objects."""
        if self.currency != other.currency:
            raise ValueError("Cannot subtract Money with different currencies")
        
        result_amount = self.amount - other.amount
        if result_amount < 0:
            raise ValueError("Result cannot be negative")
        return Money(result_amount, self.currency)
    
    def multiply(self, multiplier: Union[int, float, Decimal]) -> 'Money':
        """Multiply Money by a number."""
        try:
            mult_decimal = Decimal(str(multiplier))
            result_amount = self.amount * mult_decimal
            if result_amount < 0:
                raise ValueError("Result cannot be negative")
            return Money(result_amount, self.currency)
        except (InvalidOperation, ValueError):
            raise ValueError(f"Invalid multiplier: {multiplier}")
    
    def divide(self, divisor: Union[int, float, Decimal]) -> 'Money':
        """Divide Money by a number."""
        try:
            div_decimal = Decimal(str(divisor))
            if div_decimal == 0:
                raise ValueError("Cannot divide by zero")
            
            result_amount = self.amount / div_decimal
            return Money(result_amount, self.currency)
        except (InvalidOperation, ValueError, ZeroDivisionError):
            raise ValueError(f"Invalid divisor: {divisor}")
    
    def is_zero(self) -> bool:
        """Check if amount is zero."""
        return self.amount == Decimal('0.00')
    
    def is_positive(self) -> bool:
        """Check if amount is positive."""
        return self.amount > Decimal('0.00')
    
    def greater_than(self, other: 'Money') -> bool:
        """Check if this Money is greater than other."""
        if self.currency != other.currency:
            raise ValueError("Cannot compare Money with different currencies")
        return self.amount > other.amount
    
    def less_than(self, other: 'Money') -> bool:
        """Check if this Money is less than other."""
        if self.currency != other.currency:
            raise ValueError("Cannot compare Money with different currencies")
        return self.amount < other.amount
    
    def equals(self, other: 'Money') -> bool:
        """Check if this Money equals other."""
        if self.currency != other.currency:
            raise ValueError("Cannot compare Money with different currencies")
        return self.amount == other.amount
    
    def to_float(self) -> float:
        """Convert to float."""
        return float(self.amount)
    
    def to_string(self, include_symbol: bool = True) -> str:
        """Convert to formatted string."""
        currency_symbols = {
            'AED': 'AED ',
            'USD': '$',
            'EUR': '€',
            'GBP': '£'
        }
        
        symbol = currency_symbols.get(self.currency, f'{self.currency} ')
        formatted_amount = f"{self.amount:,.2f}"
        
        if include_symbol:
            return f"{symbol}{formatted_amount}"
        return f"{formatted_amount} {self.currency}"
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            'amount': float(self.amount),
            'currency': self.currency
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Money':
        """Create from dictionary."""
        return cls(
            amount=Decimal(str(data['amount'])),
            currency=data['currency']
        )
    
    def __str__(self) -> str:
        """String representation."""
        return self.to_string()
    
    def __repr__(self) -> str:
        """Representation."""
        return f"Money({self.amount}, '{self.currency}')"
    
    def __eq__(self, other) -> bool:
        """Equality check."""
        if not isinstance(other, Money):
            return False
        return self.amount == other.amount and self.currency == other.currency
    
    def __lt__(self, other) -> bool:
        """Less than comparison."""
        return self.less_than(other)
    
    def __le__(self, other) -> bool:
        """Less than or equal comparison."""
        return self.less_than(other) or self.equals(other)
    
    def __gt__(self, other) -> bool:
        """Greater than comparison."""
        return self.greater_than(other)
    
    def __ge__(self, other) -> bool:
        """Greater than or equal comparison."""
        return self.greater_than(other) or self.equals(other)
    
    def __add__(self, other) -> 'Money':
        """Addition operator."""
        return self.add(other)
    
    def __sub__(self, other) -> 'Money':
        """Subtraction operator."""
        return self.subtract(other)
    
    def __mul__(self, other) -> 'Money':
        """Multiplication operator."""
        return self.multiply(other)
    
    def __truediv__(self, other) -> 'Money':
        """Division operator."""
        return self.divide(other)
    
    def __hash__(self) -> int:
        """Hash based on amount and currency."""
        return hash((self.amount, self.currency))
