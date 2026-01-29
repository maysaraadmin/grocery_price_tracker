"""
Product entity representing a grocery product.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from ..value_objects.money import Money

@dataclass
class Product:
    """Represents a grocery product."""
    
    id: str
    name: str
    category: str
    description: Optional[str] = None
    brand: Optional[str] = None
    unit: Optional[str] = None
    barcode: Optional[str] = None
    image_url: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    tags: List[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate product data after initialization."""
        if not self.id or not self.id.strip():
            raise ValueError("Product ID cannot be empty")
        if not self.name or not self.name.strip():
            raise ValueError("Product name cannot be empty")
        if not self.category or not self.category.strip():
            raise ValueError("Product category cannot be empty")
    
    def update_name(self, name: str) -> None:
        """Update product name."""
        if not name or not name.strip():
            raise ValueError("Product name cannot be empty")
        self.name = name.strip()
        self.updated_at = datetime.now()
    
    def update_category(self, category: str) -> None:
        """Update product category."""
        if not category or not category.strip():
            raise ValueError("Product category cannot be empty")
        self.category = category.strip()
        self.updated_at = datetime.now()
    
    def add_tag(self, tag: str) -> None:
        """Add a tag to the product."""
        if tag and tag.strip() and tag not in self.tags:
            self.tags.append(tag.strip())
            self.updated_at = datetime.now()
    
    def remove_tag(self, tag: str) -> None:
        """Remove a tag from the product."""
        if tag in self.tags:
            self.tags.remove(tag)
            self.updated_at = datetime.now()
    
    def has_tag(self, tag: str) -> bool:
        """Check if product has a specific tag."""
        return tag in self.tags
    
    def set_brand(self, brand: str) -> None:
        """Set product brand."""
        self.brand = brand.strip() if brand else None
        self.updated_at = datetime.now()
    
    def set_unit(self, unit: str) -> None:
        """Set product unit."""
        self.unit = unit.strip() if unit else None
        self.updated_at = datetime.now()
    
    def add_metadata(self, key: str, value: any) -> None:
        """Add metadata to product."""
        self.metadata[key] = value
        self.updated_at = datetime.now()
    
    def get_metadata(self, key: str, default: any = None) -> any:
        """Get metadata value."""
        return self.metadata.get(key, default)
    
    def is_basic_necessity(self) -> bool:
        """Check if product is a basic necessity."""
        necessity_categories = [
            'dairy', 'eggs', 'meat', 'chicken', 'fruit', 
            'vegetable', 'grain', 'staple', 'oil'
        ]
        return self.category.lower() in necessity_categories
    
    def matches_search(self, search_term: str) -> bool:
        """Check if product matches search term."""
        if not search_term:
            return False
        
        search_lower = search_term.lower()
        return (
            search_lower in self.name.lower() or
            search_lower in self.category.lower() or
            (self.brand and search_lower in self.brand.lower()) or
            any(search_lower in tag.lower() for tag in self.tags)
        )
    
    def to_dict(self) -> dict:
        """Convert product to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'description': self.description,
            'brand': self.brand,
            'unit': self.unit,
            'barcode': self.barcode,
            'image_url': self.image_url,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'tags': self.tags,
            'metadata': self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Product':
        """Create product from dictionary."""
        created_at = datetime.fromisoformat(data['created_at']) if data.get('created_at') else datetime.now()
        updated_at = datetime.fromisoformat(data['updated_at']) if data.get('updated_at') else datetime.now()
        
        return cls(
            id=data['id'],
            name=data['name'],
            category=data['category'],
            description=data.get('description'),
            brand=data.get('brand'),
            unit=data.get('unit'),
            barcode=data.get('barcode'),
            image_url=data.get('image_url'),
            created_at=created_at,
            updated_at=updated_at,
            tags=data.get('tags', []),
            metadata=data.get('metadata', {})
        )
    
    def __str__(self) -> str:
        """String representation of product."""
        brand_part = f" {self.brand}" if self.brand else ""
        unit_part = f" ({self.unit})" if self.unit else ""
        return f"{self.name}{brand_part}{unit_part}"
    
    def __eq__(self, other) -> bool:
        """Check equality based on ID."""
        if not isinstance(other, Product):
            return False
        return self.id == other.id
    
    def __hash__(self) -> int:
        """Hash based on ID."""
        return hash(self.id)
