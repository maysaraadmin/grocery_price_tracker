"""
Text processing utilities.
"""

import re
from typing import List, Optional

def clean_text(text: str) -> str:
    """Clean and normalize text."""
    if not text:
        return ""
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text.strip())
    
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s\-\.,;:!?()[\]{}"\'/]', '', text)
    
    return text.strip()

def normalize_text(text: str) -> str:
    """Normalize text for comparison."""
    if not text:
        return ""
    
    # Convert to lowercase
    text = text.lower()
    
    # Remove accents and diacritics
    import unicodedata
    text = unicodedata.normalize('NFKD', text)
    text = ''.join(c for c in text if not unicodedata.combining(c))
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text.strip())
    
    return text

def extract_numbers(text: str) -> List[float]:
    """Extract all numbers from text."""
    if not text:
        return []
    
    # Find all numbers (including decimals)
    numbers = re.findall(r'\d+\.?\d*', text)
    
    # Convert to float
    return [float(num) for num in numbers]

def extract_price(text: str) -> Optional[float]:
    """Extract price from text."""
    if not text:
        return None
    
    # Look for price patterns
    price_patterns = [
        r'(\d+\.?\d*)\s*aed',
        r'aed\s*(\d+\.?\d*)',
        r'(\d+\.?\d*)\s*dirham',
        r'dirham\s*(\d+\.?\d*)',
        r'(\d+\.?\d*)\s*$',  # Just number at end
    ]
    
    for pattern in price_patterns:
        match = re.search(pattern, text.lower())
        if match:
            price_str = match.group(1) if match.groups() else match.group()
            try:
                return float(price_str)
            except ValueError:
                continue
    
    return None

def extract_keywords(text: str, keywords: List[str]) -> List[str]:
    """Extract keywords from text."""
    if not text or not keywords:
        return []
    
    normalized_text = normalize_text(text)
    found_keywords = []
    
    for keyword in keywords:
        normalized_keyword = normalize_text(keyword)
        if normalized_keyword in normalized_text:
            found_keywords.append(keyword)
    
    return found_keywords

def truncate_text(text: str, max_length: int, suffix: str = "...") -> str:
    """Truncate text to maximum length."""
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix

def remove_html_tags(text: str) -> str:
    """Remove HTML tags from text."""
    if not text:
        return ""
    
    # Remove HTML tags
    clean = re.sub(r'<[^>]+>', '', text)
    
    # Clean up extra whitespace
    clean = re.sub(r'\s+', ' ', clean.strip())
    
    return clean

def format_currency(amount: float, currency: str = "AED") -> str:
    """Format currency amount."""
    return f"{currency} {amount:,.2f}"

def parse_currency(text: str) -> Optional[float]:
    """Parse currency amount from text."""
    # Remove currency symbols and extract number
    clean_text = re.sub(r'[^\d.,]', '', text)
    clean_text = clean_text.replace(',', '')
    
    try:
        return float(clean_text)
    except ValueError:
        return None

def is_empty_or_whitespace(text: str) -> bool:
    """Check if text is empty or only whitespace."""
    return not text or text.strip() == ""

def split_text(text: str, delimiter: str = None, maxsplit: int = -1) -> List[str]:
    """Split text into parts."""
    if not text:
        return []
    
    if delimiter:
        return [part.strip() for part in text.split(delimiter, maxsplit)]
    else:
        return [part.strip() for part in text.split()]

def join_text(parts: List[str], separator: str = " ") -> str:
    """Join text parts."""
    return separator.join(part for part in parts if part)
