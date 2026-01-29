"""
Category entity representing product categories.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict, Any

@dataclass
class Category:
    """Represents a product category."""
    
    id: str
    name: str
    description: Optional[str] = None
    parent_id: Optional[str] = None
    level: int = 0  # 0=root, 1=subcategory, 2=sub-subcategory
    is_basic_necessity: bool = False
    icon: Optional[str] = None
    color: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    is_active: bool = True
    
    def __post_init__(self):
        """Validate category data after initialization."""
        if not self.id or not self.id.strip():
            raise ValueError("Category ID cannot be empty")
        if not self.name or not self.name.strip():
            raise ValueError("Category name cannot be empty")
        if self.level < 0:
            raise ValueError("Category level must be non-negative")
    
    def update_name(self, name: str) -> None:
        """Update category name."""
        if not name or not name.strip():
            raise ValueError("Category name cannot be empty")
        self.name = name.strip()
        self.updated_at = datetime.now()
    
    def update_description(self, description: str) -> None:
        """Update category description."""
        self.description = description.strip() if description else None
        self.updated_at = datetime.now()
    
    def set_parent(self, parent_id: str) -> None:
        """Set parent category."""
        self.parent_id = parent_id
        self.level = 1  # Assume subcategory level
        self.updated_at = datetime.now()
    
    def set_as_basic_necessity(self, is_basic: bool) -> None:
        """Set as basic necessity."""
        self.is_basic_necessity = is_basic
        self.updated_at = datetime.now()
    
    def add_tag(self, tag: str) -> None:
        """Add a tag to the category."""
        if tag and tag.strip() and tag not in self.tags:
            self.tags.append(tag.strip())
            self.updated_at = datetime.now()
    
    def remove_tag(self, tag: str) -> None:
        """Remove a tag from the category."""
        if tag in self.tags:
            self.tags.remove(tag)
            self.updated_at = datetime.now()
    
    def has_tag(self, tag: str) -> bool:
        """Check if category has a specific tag."""
        return tag in self.tags
    
    def set_icon(self, icon: str) -> None:
        """Set category icon."""
        self.icon = icon.strip() if icon else None
        self.updated_at = datetime.now()
    
    def set_color(self, color: str) -> None:
        """Set category color."""
        self.color = color.strip() if color else None
        self.updated_at = datetime.now()
    
    def activate(self) -> None:
        """Activate the category."""
        self.is_active = True
        self.updated_at = datetime.now()
    
    def deactivate(self) -> None:
        """Deactivate the category."""
        self.is_active = False
        self.updated_at = datetime.now()
    
    def add_metadata(self, key: str, value: Any) -> None:
        """Add metadata to category."""
        self.metadata[key] = value
        self.updated_at = datetime.now()
    
    def get_metadata(self, key: str, default: Any = None) -> Any:
        """Get metadata value."""
        return self.metadata.get(key, default)
    
    def matches_search(self, search_term: str) -> bool:
        """Check if category matches search term."""
        if not search_term:
            return False
        
        search_lower = search_term.lower()
        return (
            search_lower in self.name.lower() or
            (self.description and search_lower in self.description.lower()) or
            any(search_lower in tag.lower() for tag in self.tags)
        )
    
    def get_full_path(self, categories: Dict[str, 'Category']) -> str:
        """Get full path including parent categories."""
        path = [self.name]
        
        if self.parent_id and self.parent_id in categories:
            parent = categories[self.parent_id]
            parent_path = parent.get_full_path(categories)
            path = parent_path + path
        
        return " > ".join(path)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert category to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'parent_id': self.parent_id,
            'level': self.level,
            'is_basic_necessity': self.is_basic_necessity,
            'icon': self.icon,
            'color': self.color,
            'tags': self.tags,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'metadata': self.metadata,
            'is_active': self.is_active
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Category':
        """Create category from dictionary."""
        created_at = datetime.fromisoformat(data['created_at']) if data.get('created_at') else datetime.now()
        updated_at = datetime.fromisoformat(data['updated_at']) if data.get('updated_at') else datetime.now()
        
        return cls(
            id=data['id'],
            name=data['name'],
            description=data.get('description'),
            parent_id=data.get('parent_id'),
            level=data.get('level', 0),
            is_basic_necessity=data.get('is_basic_necessity', False),
            icon=data.get('icon'),
            color=data.get('color'),
            tags=data.get('tags', []),
            created_at=created_at,
            updated_at=updated_at,
            metadata=data.get('metadata', {}),
            is_active=data.get('is_active', True)
        )
    
    def __str__(self) -> str:
        """String representation of category."""
        return self.name
    
    def __eq__(self, other) -> bool:
        """Check equality based on ID."""
        if not isinstance(other, Category):
            return False
        return self.id == other.id
    
    def __hash__(self) -> int:
        """Hash based on ID."""
        return hash(self.id)
