# 🏗️ Modular Architecture Guide

## 📋 Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Layer Structure](#layer-structure)
3. [Design Patterns](#design-patterns)
4. [Development Guidelines](#development-guidelines)
5. [Adding New Features](#adding-new-features)
6. [Testing Strategy](#testing-strategy)
7. [Deployment & Scaling](#deployment--scaling)

## 🏗️ Architecture Overview

The Grocery Price Tracker follows a **clean, modular architecture** with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Presentation Layer                               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────────────────────┐ │
│  │    GUI      │  │     CLI      │  │            API (Future)               │ │
│  │  (PyQt6)    │  │  (Click)     │  │            (FastAPI)                 │ │
│  └─────────────┘  └─────────────┘� └─────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────────────┐
│                    Application Layer                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────────────────────┐ │
│  │ Use Cases  │  │  Commands    │  │           Queries                      │ │
│  │ (Business)  │  │ (Actions)    │  │           (Data)                       │ │
│  └─────────────┘  └─────────────┘� └─────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────────────┐
│                    Domain Layer                                   │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────────────────────┐ │
  │  Entities    │  │Value Objects │  │           Events                        │
  │  (Business)  │  │ (Data)      │  │           (Events)                       │
│  └─────────────┘  └─────────────┘ └─────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────────────┐
│                    Services Layer                                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  │
  │  Search      │  │ Data Sources │  │  Mapping     │  │ Pricing     │
  │  (Logic)     │  │ (External)  │  │  (Visual)    │  │ (Analysis) │
│  └─────────────┘  └─────────────┘� └─────────────┘ └─────────────┘ │
└─────────────────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────────────┐
│                Infrastructure Layer                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐ ┌─────────────┐ │
  │  Database    │  │     HTTP     │  │    Cache     │  │   Logging   │
  │  (Storage)   │  │ (Network)   │  │ (Memory)    │  │ (Output)   │
│  └─────────────┘  └─────────────┘  └─────────────┘ └─────────────┘ │
└─────────────────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────────────┐
│                      Core Layer                                   │
  │  ┌─────────────┐  ┌─────────────┐ ┌─────────────┐  │
  │  Interfaces  │  │ Exceptions  │  │  Config      │
  │  (Contracts) │  │ (Errors)    │  │  (Settings)  │
  │  └─────────────┘  └─────────────┘ └─────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────────────┐
│                      Shared Layer                                   │
  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐  │
  │    Utils     │  │  Constants  │  │   Helpers    │
  │  (Functions)  │  │  (Values)   │  │  (Utilities)  │
  │  └─────────────┘ └─────────────┘ └─────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

## 📁 Layer Structure

### **Core Layer** (`core/`)
- **Purpose**: Define contracts and fundamental abstractions
- **Components**:
  - `interfaces.py` - Abstract interfaces for all services
  - `exceptions.py` - Custom exception hierarchy
  - `config.py` - Configuration management

### **Domain Layer** (`domain/`)
- **Purpose**: Business entities and value objects
- **Components**:
  - `entities/` - Core business entities (Product, Store, Price, Category)
  - `value_objects/` - Immutable value objects (Money, Location, ContactInfo)

### **Services Layer** (`services/`)
- **Purpose**: Business logic and external integrations
- **Components**:
  - `search/` - Search services (async, parallel, necessities)
  - `data_sources/` - External data source integrations
  - `mapping/` - Mapping and visualization services
  - `pricing/` - Price collection and analysis

### **Infrastructure Layer** (`infrastructure/`)
- **Purpose**: Technical infrastructure and external services
- **Components**:
  - `database/` - Database connections and repositories
  - `http/` - HTTP client and session management
  - `cache/` - Caching implementations
  - `logging/` - Logging infrastructure

### **Application Layer** (`application/`)
- **Purpose**: Application-specific business logic
- **Components**:
  - `use_cases/` - Business use cases
  - `commands/` - Command pattern implementations
  - `queries/` - Query pattern implementations

### **Presentation Layer** (`presentation/`)
- **Purpose**: User interfaces and external APIs
- **Components**:
  - `gui/` - PyQt6 graphical interface
  - `cli/` - Command-line interface
  - `api/` - REST API (future)

### **Shared Layer** (`shared/`)
- **Purpose**: Common utilities and constants
- **Components**:
  - `utils/` - Utility functions
  - `constants/` - Application constants
  - `helpers/` - Helper functions

## 🎯 Design Patterns

### **1. Repository Pattern**
```python
# Domain entity
class Product:
    def __init__(self, id: str, name: str):
        self.id = id
        self.name = name

# Infrastructure repository
class ProductRepository:
    def save(self, product: Product) -> bool:
        # Save to database
        pass
    
    def find_by_id(self, id: str) -> Optional[Product]:
        # Find from database
        pass
```

### **2. Factory Pattern**
```python
# Service factory
class ServiceFactory:
    @staticmethod
    def create_search_service(type: str) -> SearchServiceInterface:
        if type == "async":
            return AsyncSearchService()
        elif type == "parallel":
            return ParallelSearchService()
        else:
            raise ValueError(f"Unknown service type: {type}")
```

### **3. Observer Pattern**
```python
# Domain events
class PriceUpdatedEvent:
    def __init__(self, product_id: str, old_price: float, new_price: float):
        self.product_id = product_id
        self.old_price = old_price
        self.new_price = new_price

# Event publisher
class EventPublisher:
    def __init__(self):
        self._observers = []
    
    def subscribe(self, observer):
        self._observers.append(observer)
    
    def publish(self, event):
        for observer in self._observers:
            observer.handle(event)
```

### **4. Strategy Pattern**
```python
# Search strategy interface
class SearchStrategy(ABC):
    @abstractmethod
    async def search(self, query: str) -> List[SearchResult]:
        pass

# Concrete strategies
class AsyncSearchStrategy(SearchStrategy):
    async def search(self, query: str) -> List[SearchResult]:
        # Async implementation
        pass
```

### **5. Command Pattern**
```python
# Command interface
class Command(ABC):
    @abstractmethod
    async def execute(self) -> Any:
        pass

# Concrete command
class SearchCommand(Command):
    def __init__(self, item_name: str):
        self.item_name = item_name
    
    async def execute(self) -> List[SearchResult]:
        # Execute search
        pass
```

## 📝 Development Guidelines

### **1. SOLID Principles**

#### **Single Responsibility**
```python
# ✅ Good: Single responsibility
class PriceCalculator:
    def calculate_total(self, prices: List[float]) -> float:
        return sum(prices)

# ❌ Bad: Multiple responsibilities
class PriceService:
    def calculate_total(self, prices: List[float]) -> float:
        return sum(prices)
    
    def save_to_database(self, prices: List[float]) -> bool:
        # Should be in separate repository
        pass
```

#### **Open/Closed Principle**
```python
# ✅ Good: Open for extension
class SearchService:
    def __init__(self, strategy: SearchStrategy):
        self.strategy = strategy
    
    async def search(self, query: str) -> List[SearchResult]:
        return await self.strategy.search(query)

# ❌ Bad: Closed for modification
class SearchService:
    async def search(self, query: str) -> List[Result]:
        # Hardcoded implementation
        pass
```

#### **Dependency Inversion**
```python
# ✅ Good: Depend on abstractions
class PriceAnalyzer:
    def __init__(self, repository: PriceRepositoryInterface):
        self.repository = repository
    
    def analyze_prices(self, product_id: str) -> List[Price]:
        return self.repository.find_by_product(product_id)

# ❌ Bad: Depend on concretions
class PriceAnalyzer:
    def __init__(self):
        self.repository = SQLiteRepository()  # Concrete dependency
```

### **2. Code Organization**

#### **File Naming**
- Use `snake_case` for files and directories
- Use `PascalCase` for classes
- Use `UPPER_CASE` for constants

#### **Module Structure**
```python
# ✅ Good: Clear module structure
services/
├── __init__.py
├── search/
│   ├── __init__.py
│   ├── base.py
│   ├── async_search.py
│   └── necessities_search.py
└── data_sources/
    ├── __init__.py
    ├── base.py
    └── wowdeals.py

# ❌ Bad: Poor organization
services/
├── search_service.py
├── data_source_service.py
├── price_collector.py
```

#### **Import Organization**
```python
# ✅ Good: Organized imports
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field

from ...core.interfaces import SearchServiceInterface
from ...core.exceptions import SearchError
from ...domain.entities import Product

# ❌ Bad: Disorganized imports
import sys
import os
import json
from typing import *
from core import *
```

### **3. Error Handling**

#### **Custom Exceptions**
```python
# ✅ Good: Specific exceptions
class SearchError(GroceryPriceTrackerError):
    def __init__(self, message: str, search_term: str = None):
        super().__init__(message, "SEARCH_ERROR")
        self.search_term = search_term

# ❌ Bad: Generic exceptions
class Error(Exception):
    pass

try:
    result = await search_service.search_prices("milk")
except SearchError as e:
    logger.error(f"Search failed: {e}")
```

#### **Graceful Degradation**
```python
# ✅ Good: Graceful degradation
async def search_with_fallback(query: str):
    try:
        return await primary_search.search(query)
    except NetworkError:
        logger.warning("Primary search failed, using fallback")
        return await fallback_search.search(query)
```

## 🔧 Adding New Features

### **1. Adding New Data Source**

#### **Step 1: Create Data Source Class**
```python
# services/data_sources/newstore.py
from ...core.interfaces import DataSourceInterface
from .base import BaseDataSource

class NewStoreService(BaseDataSource):
    async def fetch_data(self, endpoint: str, params: Dict[str, Any] = None):
        # Implementation
        pass
    
    async def extract_stores(self, data: Any) -> List[StoreInfo]:
        # Implementation
        pass
    
    async def extract_offers(self, data: Any) -> List[SearchResult]:
        # Implementation
        pass
```

#### **Step 2: Register Service**
```python
# services/data_sources/__init__.py
from .newstore import NewStoreService

__all__ = [
    'NewStoreService',
    # ... other services
]
```

#### **Step 3: Add Configuration**
```json
{
  "newstore": {
    "id": "newstore",
    "name": "New Store",
    "url": "https://www.newstore.com",
    "search_endpoint": "/search",
    "currency": "AED",
    "requires_selenium": false
  }
}
```

### **2. Adding New Use Case**

#### **Step 1: Define Request/Response**
```python
# application/use_cases/compare_stores.py
from dataclasses import dataclass
from typing import List

@dataclass
class CompareStoresRequest:
    item_name: str
    store_ids: List[str]

@dataclass
class CompareStoresResponse:
    comparison: Dict[str, List[SearchResult]]
    cheapest_store: Optional[str]
    price_difference: Optional[float]
```

#### **Step 2: Implement Use Case**
```python
# application/use_cases/compare_stores.py
class CompareStoresUseCase:
    def __init__(self, search_service: SearchServiceInterface):
        self.search_service = search_service
    
    async def execute(self, request: CompareStoresRequest) -> CompareStoresResponse:
        # Implementation
        pass
```

#### **Step 3: Add Command**
```python
# application/commands/compare_command.py
@dataclass
class CompareCommand:
    item_name: str
    stores: List[str]
```

### **3. Adding New GUI Component**

#### **Step 1: Create Widget**
```python
# presentation/gui/widgets/price_chart.py
from PyQt6.QtWidgets import QWidget
from pyqtchart import QChart, QLineSeries

class PriceChartWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.chart = QChart()
        self.setup_ui()
    
    def setup_ui(self):
        # Implementation
        pass
```

#### **Step 2: Integrate in Main Window**
```python
# presentation/gui/main_window.py
from .widgets.price_chart import PriceChartWidget

class MainWindow(QMainWindow):
    def create_price_tab(self):
        # Add price chart widget
        self.price_chart = PriceChartWidget()
        tab_widget.addTab(self.price_chart, "📈 Price Chart")
```

## 🧪 Testing Strategy

### **1. Unit Testing**
```python
# tests/test_services/test_search.py
import pytest
from unittest.mock import AsyncMock, patch

class TestAsyncSearchService:
    @pytest.fixture
    def service(self):
        return AsyncSearchService()
    
    @pytest.mark.asyncio
    async def test_search_prices(self, service):
        # Test implementation
        pass
```

### **2. Integration Testing**
```python
# tests/integration/test_search_integration.py
import pytest
from ...services.search import AsyncSearchService
from ...infrastructure.database import DatabaseConnection

class TestSearchIntegration:
    @pytest.mark.asyncio
    async def test_search_with_database(self):
        # Test integration
        pass
```

### **3. End-to-End Testing**
```python
# tests/e2e/test_user_workflows.py
import pytest
from ...presentation.gui.main_window import MainWindow

class TestUserWorkflows:
    def test_search_workflow(self):
        # Test complete user workflow
        pass
```

## 🚀 Deployment & Scaling

### **1. Configuration Management**
```yaml
# config/settings.yaml
environment: "production"
database:
  path: "/data/prices.db"
  backup_enabled: true
  backup_interval: 3600

search:
  max_workers: 24
  timeout: 60
  cache_ttl: 600

api:
  enabled: true
  host: "0.0.0.0"
  port: 8000
```

### **2. Horizontal Scaling**
```python
# Multiple service instances
services = [
    AsyncSearchService(max_workers=8),
    AsyncSearchService(max_workers=8),
    AsyncSearchService(max_workers=8)
]

# Load balancing
for i, service in enumerate(services):
    service.start_processing()
```

### **3. Caching Strategy**
```python
# Multi-level caching
cache_manager = CacheManager({
    'memory': MemoryCache(max_size=1000, ttl=300),
    'redis': RedisCache(max_size=10000, ttl=3600),
    'file': FileCache(max_size=50000, ttl=7200)
})
```

### **4. Database Scaling**
```python
# Connection pooling
database_pool = ConnectionPool(
    min_connections=5,
    max_connections=20,
    connection_timeout=30
)
```

## 📚 Documentation

### **1. Code Documentation**
```python
"""
Async search service for high-performance price searching.

This service provides:
- Concurrent searches across multiple stores
- Intelligent caching
- Error handling and retry logic
- Performance monitoring

Example:
    service = AsyncSearchService()
    results = await service.search_prices("milk")
"""
```

### **2. API Documentation**
```python
"""
Search for prices of an item across multiple stores.

Args:
    item_name (str): Name of the item to search for
    stores (List[str], optional): Specific stores to search
    max_results (int, optional): Maximum results per store

Returns:
    List[SearchResult]: List of search results sorted by price

Raises:
    SearchError: If search fails
    ValidationError: If parameters are invalid
"""
```

### **3. Architecture Documentation**
- Layer responsibilities
- Interface contracts
- Data flow diagrams
- Deployment guides

## 🎯 Benefits of Modular Architecture

### **1. Maintainability**
- ✅ **Easy to Locate**: Clear file organization
- ✅ **Isolated Changes**: Modify one module without affecting others
- ✅ **Focused Modules**: Each module has single responsibility
- ✅ **Clear Dependencies**: Explicit interface dependencies

### **2. Scalability**
- ✅ **Horizontal Scaling**: Add multiple service instances
- ✅ **Vertical Scaling**: Optimize individual components
- ✅ **Plugin Architecture**: Easy to add new features
- ✅ **Microservice Ready**: Components can be extracted

### **3. Testability**
- ✅ **Unit Tests**: Each module can be tested independently
- **Mocking**: Easy to mock dependencies
- **Integration Tests**: Test module interactions
- **E2E Tests**: Test complete workflows

### **4. Development Speed**
- ✅ **Parallel Development**: Teams can work on different modules
- **Quick Onboarding**: New developers can focus on specific areas
- **Code Reuse**: Components can be reused across projects
- **Clear Contracts**: Interfaces define expected behavior

### **5. Production Readiness**
- ✅ **Error Handling**: Comprehensive error management
- **Logging**: Structured logging with context
- **Monitoring**: Performance metrics and health checks
- **Configuration**: Flexible configuration management

---

**🎉 This modular architecture provides a solid foundation for future development, maintenance, and scaling of the Grocery Price Tracker!**
