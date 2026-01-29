"""
Store entity representing a grocery store.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict, Any
from ..value_objects.location import Location
from ..value_objects.contact_info import ContactInfo

@dataclass
class Store:
    """Represents a grocery store."""
    
    id: str
    name: str
    url: str
    location: Optional[Location] = None
    contact_info: Optional[ContactInfo] = None
    rating: Optional[float] = None
    features: List[str] = field(default_factory=list)
    store_type: Optional[str] = None  # supermarket, hypermarket, convenience
    operating_hours: Optional[Dict[str, str]] = None
    payment_methods: List[str] = field(default_factory=list)
    services: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    is_active: bool = True
    
    def __post_init__(self):
        """Validate store data after initialization."""
        if not self.id or not self.id.strip():
            raise ValueError("Store ID cannot be empty")
        if not self.name or not self.name.strip():
            raise ValueError("Store name cannot be empty")
        if not self.url or not self.url.strip():
            raise ValueError("Store URL cannot be empty")
        
        # Validate rating
        if self.rating is not None and (self.rating < 0 or self.rating > 5):
            raise ValueError("Store rating must be between 0 and 5")
    
    def update_name(self, name: str) -> None:
        """Update store name."""
        if not name or not name.strip():
            raise ValueError("Store name cannot be empty")
        self.name = name.strip()
        self.updated_at = datetime.now()
    
    def update_location(self, location: Location) -> None:
        """Update store location."""
        self.location = location
        self.updated_at = datetime.now()
    
    def update_contact_info(self, contact_info: ContactInfo) -> None:
        """Update contact information."""
        self.contact_info = contact_info
        self.updated_at = datetime.now()
    
    def set_rating(self, rating: float) -> None:
        """Set store rating."""
        if rating < 0 or rating > 5:
            raise ValueError("Store rating must be between 0 and 5")
        self.rating = rating
        self.updated_at = datetime.now()
    
    def add_feature(self, feature: str) -> None:
        """Add a feature to the store."""
        if feature and feature.strip() and feature not in self.features:
            self.features.append(feature.strip())
            self.updated_at = datetime.now()
    
    def remove_feature(self, feature: str) -> None:
        """Remove a feature from the store."""
        if feature in self.features:
            self.features.remove(feature)
            self.updated_at = datetime.now()
    
    def has_feature(self, feature: str) -> bool:
        """Check if store has a specific feature."""
        return feature in self.features
    
    def add_service(self, service: str) -> None:
        """Add a service to the store."""
        if service and service.strip() and service not in self.services:
            self.services.append(service.strip())
            self.updated_at = datetime.now()
    
    def remove_service(self, service: str) -> None:
        """Remove a service from the store."""
        if service in self.services:
            self.services.remove(service)
            self.updated_at = datetime.now()
    
    def has_service(self, service: str) -> bool:
        """Check if store has a specific service."""
        return service in self.services
    
    def add_payment_method(self, method: str) -> None:
        """Add a payment method."""
        if method and method.strip() and method not in self.payment_methods:
            self.payment_methods.append(method.strip())
            self.updated_at = datetime.now()
    
    def set_operating_hours(self, hours: Dict[str, str]) -> None:
        """Set operating hours."""
        self.operating_hours = hours
        self.updated_at = datetime.now()
    
    def is_open_now(self) -> bool:
        """Check if store is currently open."""
        if not self.operating_hours:
            return True  # Assume open if no hours specified
        
        from datetime import datetime
        now = datetime.now()
        day_name = now.strftime("%A").lower()
        
        if day_name in self.operating_hours:
            hours_str = self.operating_hours[day_name]
            # Simple parsing - would need more sophisticated logic for real implementation
            return "closed" not in hours_str.lower()
        
        return True
    
    def activate(self) -> None:
        """Activate the store."""
        self.is_active = True
        self.updated_at = datetime.now()
    
    def deactivate(self) -> None:
        """Deactivate the store."""
        self.is_active = False
        self.updated_at = datetime.now()
    
    def add_metadata(self, key: str, value: Any) -> None:
        """Add metadata to store."""
        self.metadata[key] = value
        self.updated_at = datetime.now()
    
    def get_metadata(self, key: str, default: Any = None) -> Any:
        """Get metadata value."""
        return self.metadata.get(key, default)
    
    def matches_search(self, search_term: str) -> bool:
        """Check if store matches search term."""
        if not search_term:
            return False
        
        search_lower = search_term.lower()
        return (
            search_lower in self.name.lower() or
            (self.store_type and search_lower in self.store_type.lower()) or
            any(search_lower in feature.lower() for feature in self.features) or
            any(search_lower in service.lower() for service in self.services)
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert store to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'url': self.url,
            'location': self.location.to_dict() if self.location else None,
            'contact_info': self.contact_info.to_dict() if self.contact_info else None,
            'rating': self.rating,
            'features': self.features,
            'store_type': self.store_type,
            'operating_hours': self.operating_hours,
            'payment_methods': self.payment_methods,
            'services': self.services,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'metadata': self.metadata,
            'is_active': self.is_active
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Store':
        """Create store from dictionary."""
        created_at = datetime.fromisoformat(data['created_at']) if data.get('created_at') else datetime.now()
        updated_at = datetime.fromisoformat(data['updated_at']) if data.get('updated_at') else datetime.now()
        
        location = None
        if data.get('location'):
            from ..value_objects.location import Location
            location = Location.from_dict(data['location'])
        
        contact_info = None
        if data.get('contact_info'):
            from ..value_objects.contact_info import ContactInfo
            contact_info = ContactInfo.from_dict(data['contact_info'])
        
        return cls(
            id=data['id'],
            name=data['name'],
            url=data['url'],
            location=location,
            contact_info=contact_info,
            rating=data.get('rating'),
            features=data.get('features', []),
            store_type=data.get('store_type'),
            operating_hours=data.get('operating_hours'),
            payment_methods=data.get('payment_methods', []),
            services=data.get('services', []),
            created_at=created_at,
            updated_at=updated_at,
            metadata=data.get('metadata', {}),
            is_active=data.get('is_active', True)
        )
    
    def __str__(self) -> str:
        """String representation of store."""
        return f"{self.name} ({self.store_type})" if self.store_type else self.name
    
    def __eq__(self, other) -> bool:
        """Check equality based on ID."""
        if not isinstance(other, Store):
            return False
        return self.id == other.id
    
    def __hash__(self) -> int:
        """Hash based on ID."""
        return hash(self.id)
