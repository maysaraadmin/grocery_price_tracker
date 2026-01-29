"""
Value objects module.
"""

from .money import Money
from .location import Location
from .contact_info import ContactInfo

__all__ = [
    'Money',
    'Location',
    'ContactInfo'
]
