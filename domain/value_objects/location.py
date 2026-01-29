"""
Location value object representing geographic location.
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, Any
import json

@dataclass(frozen=True)
class Location:
    """Immutable location value object."""
    
    latitude: float
    longitude: float
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    coordinates_system: str = "WGS84"
    
    def __post_init__(self):
        """Validate location data after initialization."""
        if not (-90 <= self.latitude <= 90):
            raise ValueError("Latitude must be between -90 and 90 degrees")
        if not (-180 <= self.longitude <= 180):
            raise ValueError("Longitude must be between -180 and 180 degrees")
    
    @classmethod
    def from_coordinates(cls, latitude: float, longitude: float, **kwargs) -> 'Location':
        """Create Location from coordinates."""
        return cls(latitude=latitude, longitude=longitude, **kwargs)
    
    @classmethod
    def from_address(cls, address: str, **kwargs) -> 'Location':
        """Create Location from address (coordinates would need geocoding)."""
        return cls(latitude=0.0, longitude=0.0, address=address, **kwargs)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Location':
        """Create Location from dictionary."""
        return cls(
            latitude=data['latitude'],
            longitude=data['longitude'],
            address=data.get('address'),
            city=data.get('city'),
            state=data.get('state'),
            country=data.get('country'),
            postal_code=data.get('postal_code'),
            coordinates_system=data.get('coordinates_system', 'WGS84')
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert Location to dictionary."""
        return {
            'latitude': self.latitude,
            'longitude': self.longitude,
            'address': self.address,
            'city': self.city,
            'state': self.state,
            'country': self.country,
            'postal_code': self.postal_code,
            'coordinates_system': self.coordinates_system
        }
    
    def to_json(self) -> str:
        """Convert Location to JSON string."""
        return json.dumps(self.to_dict())
    
    @classmethod
    def from_json(cls, json_str: str) -> 'Location':
        """Create Location from JSON string."""
        data = json.loads(json_str)
        return cls.from_dict(data)
    
    def get_coordinates_tuple(self) -> tuple:
        """Get coordinates as (latitude, longitude) tuple."""
        return (self.latitude, self.longitude)
    
    def get_coordinates_string(self, precision: int = 6) -> str:
        """Get coordinates as formatted string."""
        return f"{self.latitude:.{precision}f}, {self.longitude:.{precision}f}"
    
    def distance_to(self, other: 'Location') -> float:
        """Calculate distance to another location in kilometers using Haversine formula."""
        from math import radians, cos, sin, asin, sqrt
        
        # Earth radius in kilometers
        R = 6371.0
        
        # Convert to radians
        lat1, lon1 = radians(self.latitude), radians(self.longitude)
        lat2, lon2 = radians(other.latitude), radians(other.longitude)
        
        # Differences
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        # Haversine formula
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        
        return R * c
    
    def is_within_radius(self, center: 'Location', radius_km: float) -> bool:
        """Check if location is within specified radius from center."""
        return self.distance_to(center) <= radius_km
    
    def get_bounding_box(self, radius_km: float) -> Dict[str, float]:
        """Get bounding box coordinates for a given radius."""
        # Approximate degrees per kilometer
        lat_deg_per_km = 1 / 111.0  # Approximate
        lon_deg_per_km = 1 / (111.0 * abs(cos(radians(self.latitude)))) if self.latitude != 0 else 1/111.0
        
        lat_delta = radius_km * lat_deg_per_km
        lon_delta = radius_km * lon_deg_per_km
        
        return {
            'min_lat': self.latitude - lat_delta,
            'max_lat': self.latitude + lat_delta,
            'min_lon': self.longitude - lon_delta,
            'max_lon': self.longitude + lon_delta
        }
    
    def get_full_address(self) -> str:
        """Get full address string."""
        parts = []
        
        if self.address:
            parts.append(self.address)
        
        if self.city:
            parts.append(self.city)
        
        if self.state:
            parts.append(self.state)
        
        if self.country:
            parts.append(self.country)
        
        if self.postal_code:
            parts.append(self.postal_code)
        
        return ", ".join(parts)
    
    def is_valid(self) -> bool:
        """Check if location has valid coordinates."""
        return (-90 <= self.latitude <= 90) and (-180 <= self.longitude <= 180)
    
    def __str__(self) -> str:
        """String representation."""
        if self.address:
            return f"{self.address} ({self.get_coordinates_string()})"
        return f"({self.get_coordinates_string()})"
    
    def __repr__(self) -> str:
        """Representation."""
        return f"Location({self.latitude}, {self.longitude})"
    
    def __eq__(self, other) -> bool:
        """Equality check."""
        if not isinstance(other, Location):
            return False
        return (self.latitude == other.latitude and 
                self.longitude == other.longitude and
                self.address == other.address)
    
    def __hash__(self) -> int:
        """Hash based on coordinates and address."""
        return hash((self.latitude, self.longitude, self.address))
