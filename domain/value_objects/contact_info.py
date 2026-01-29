"""
ContactInfo value object representing contact information.
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, Any
import re

@dataclass(frozen=True)
class ContactInfo:
    """Immutable contact information value object."""
    
    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    fax: Optional[str] = None
    address: Optional[str] = None
    contact_person: Optional[str] = None
    opening_hours: Optional[str] = None
    
    def __post_init__(self):
        """Validate contact information after initialization."""
        if self.phone and not self._is_valid_phone(self.phone):
            raise ValueError("Invalid phone number format")
        if self.email and not self._is_valid_email(self.email):
            raise ValueError("Invalid email format")
        if self.website and not self._is_valid_url(self.website):
            raise ValueError("Invalid website URL format")
    
    @staticmethod
    def _is_valid_phone(phone: str) -> bool:
        """Validate phone number format."""
        # Remove common phone number formatting
        cleaned = re.sub(r'[\s\-\(\)]+', '', phone)
        # Check if it's a valid phone number (basic validation)
        return bool(re.match(r'^\+?\d{7,15}$', cleaned))
    
    @staticmethod
    def _is_valid_email(email: str) -> bool:
        """Validate email format."""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def _is_valid_url(url: str) -> bool:
        """Validate URL format."""
        pattern = r'^https?://[^\s/$.?#].[^\s]*$'
        return bool(re.match(pattern, url))
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ContactInfo':
        """Create ContactInfo from dictionary."""
        return cls(
            phone=data.get('phone'),
            email=data.get('email'),
            website=data.get('website'),
            fax=data.get('fax'),
            address=data.get('address'),
            contact_person=data.get('contact_person'),
            opening_hours=data.get('opening_hours')
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert ContactInfo to dictionary."""
        return {
            'phone': self.phone,
            'email': self.email,
            'website': self.website,
            'fax': self.fax,
            'address': self.address,
            'contact_person': self.contact_person,
            'opening_hours': self.opening_hours
        }
    
    def has_phone(self) -> bool:
        """Check if phone number is available."""
        return self.phone is not None
    
    def has_email(self) -> bool:
        """Check if email is available."""
        return self.email is not None
    
    def has_website(self) -> bool:
        """Check if website is available."""
        return self.website is not None
    
    def get_formatted_phone(self) -> Optional[str]:
        """Get formatted phone number."""
        if not self.phone:
            return None
        
        # Basic phone formatting
        cleaned = re.sub(r'[^\d+]', '', self.phone)
        
        if len(cleaned) == 10:
            # Format as (XXX) XXX-XXXX
            return f"({cleaned[:3]}) {cleaned[3:6]}-{cleaned[6:]}"
        elif len(cleaned) == 7:
            # Format as XXX-XXXX
            return f"{cleaned[:3]}-{cleaned[3:]}"
        
        return self.phone
    
    def get_primary_contact(self) -> Optional[str]:
        """Get primary contact method."""
        if self.phone:
            return self.get_formatted_phone()
        elif self.email:
            return self.email
        elif self.website:
            return self.website
        return None
    
    def __str__(self) -> str:
        """String representation."""
        contacts = []
        
        if self.phone:
            contacts.append(f"📞 {self.get_formatted_phone()}")
        if self.email:
            contacts.append(f"📧 {self.email}")
        if self.website:
            contacts.append(f"🌐 {self.website}")
        
        return " | ".join(contacts) if contacts else "No contact info"
    
    def __repr__(self) -> str:
        """Representation."""
        return f"ContactInfo(phone={self.phone}, email={self.email})"
