"""
Application constants.
"""

# Store categories
STORE_CATEGORIES = {
    'supermarket': 'Supermarket',
    'hypermarket': 'Hypermarket',
    'convenience': 'Convenience Store',
    'discount': 'Discount Store',
    'online': 'Online Store',
    'wholesale': 'Wholesale'
}

# Product categories
CATEGORIES = {
    'dairy': 'Dairy & Eggs',
    'meat': 'Meat & Poultry',
    'fruits': 'Fresh Fruits',
    'vegetables': 'Fresh Vegetables',
    'grains': 'Grains & Staples',
    'oil': 'Cooking Oils',
    'beverages': 'Beverages',
    'snacks': 'Snacks & Confectionery',
    'household': 'Household Items',
    'personal_care': 'Personal Care',
    'baby': 'Baby Products'
}

# Basic necessities categories
BASIC_NECESSITIES_CATEGORIES = [
    'dairy',
    'eggs', 
    'meat',
    'fruits',
    'vegetables',
    'grains',
    'oil'
]

# Store types
STORE_TYPES = {
    'lulu': 'Lulu Hypermarket',
    'carrefour': 'Carrefour',
    'nesto': 'Nesto Hypermarket',
    'sharjah_coop': 'Sharjah Co-operative Society',
    'union_coop': 'Union Co-operative Society',
    'al_maya': 'Al Maya',
    'spinneys': 'Spinneys',
    'choithram': 'Choithram',
    'westzone': 'West Zone'
}

# Common store features
STORE_FEATURES = [
    'parking',
    'pharmacy',
    'atm',
    'bakery',
    'butcher',
    'seafood',
    'deli',
    'organic',
    'halal',
    '24_hours',
    'home_delivery',
    'online_ordering',
    'loyalty_program',
    'cafe',
    'money_exchange',
    'bill_payment',
    'customer_service'
]

# Payment methods
PAYMENT_METHODS = [
    'cash',
    'card',
    'credit_card',
    'debit_card',
    'mobile_payment',
    'online_payment',
    'apple_pay',
    'google_pay',
    'samsung_pay',
    'wallet'
]

# Availability statuses
AVAILABILITY_STATUSES = [
    'available',
    'out_of_stock',
    'limited',
    'discontinued'
]

# Default configuration values
DEFAULT_CONFIG = {
    'search_timeout': 30,
    'max_workers': 12,
    'cache_ttl': 300,
    'retry_attempts': 3,
    'max_results_per_store': 10
}

# API endpoints
API_ENDPOINTS = {
    'stores': '/api/stores',
    'products': '/api/products',
    'prices': '/api/prices',
    'search': '/api/search',
    'compare': '/api/compare'
}

# File paths
DATA_DIR = 'data'
LOGS_DIR = 'logs'
CONFIG_DIR = 'config'
CACHE_DIR = 'cache'

# File extensions
SUPPORTED_IMAGE_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']
SUPPORTED_DATA_EXTENSIONS = ['.json', '.csv', '.xml', '.yaml', '.yml']

# Error messages
ERROR_MESSAGES = {
    'invalid_price': 'Invalid price format',
    'invalid_email': 'Invalid email address',
    'invalid_phone': 'Invalid phone number',
    'invalid_url': 'Invalid URL format',
    'store_not_found': 'Store not found',
    'product_not_found': 'Product not found',
    'no_results': 'No results found',
    'network_error': 'Network connection error',
    'parsing_error': 'Data parsing error'
}
