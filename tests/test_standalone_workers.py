#!/usr/bin/env python3
"""
Unit tests for standalone workers.
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from presentation.gui.standalone_workers import StandaloneNumbeoService


class TestStandaloneNumbeoService(unittest.TestCase):
    """Test cases for StandaloneNumbeoService."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.service = StandaloneNumbeoService()
    
    def test_initialization(self):
        """Test service initialization."""
        self.assertIsNotNone(self.service.dubai_url)
        self.assertIsNotNone(self.service.uae_url)
        self.assertIsNotNone(self.service.item_mapping)
        self.assertIn('milk', self.service.item_mapping)
    
    def test_item_mapping(self):
        """Test item mapping functionality."""
        # Test basic mappings
        self.assertEqual(self.service.item_mapping['milk'], 'Milk (Regular, 1 Liter)')
        self.assertEqual(self.service.item_mapping['eggs'], 'Eggs (12, Large Size)')
        self.assertEqual(self.service.item_mapping['chicken'], 'Chicken Fillets (1 kg)')
        
        # Test that mapping contains expected items
        expected_items = ['milk', 'eggs', 'chicken', 'apples', 'bananas', 'rice']
        for item in expected_items:
            self.assertIn(item, self.service.item_mapping)
    
    def test_clean_price(self):
        """Test price cleaning functionality."""
        # Test valid price strings
        self.assertEqual(self.service._clean_price("AED 5.50"), 5.50)
        self.assertEqual(self.service._clean_price("$3.25"), 3.25)
        self.assertEqual(self.service._clean_price("12.99"), 12.99)
        
        # Test invalid price strings
        self.assertEqual(self.service._clean_price(""), 0.0)
        self.assertEqual(self.service._clean_price("N/A"), 0.0)
        self.assertEqual(self.service._clean_price("Not available"), 0.0)
    
    @patch('requests.Session.get')
    def test_scrape_prices_success(self, mock_get):
        """Test successful price scraping."""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.content = b'''
        <html>
            <table class="data_wide_table">
                <tr><td>Milk (Regular, 1 Liter)</td><td>AED 5.50</td></tr>
                <tr><td>Eggs (12, Large Size)</td><td>AED 12.00</td></tr>
            </table>
        </html>
        '''
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        result = self.service._scrape_prices("http://test.com", "Test")
        
        self.assertIsInstance(result, dict)
        self.assertGreater(len(result), 0)
        self.assertIn('Milk (Regular, 1 Liter)', result)
        self.assertEqual(result['Milk (Regular, 1 Liter)']['price'], 5.50)
    
    @patch('requests.Session.get')
    def test_scrape_prices_http_error(self, mock_get):
        """Test price scraping with HTTP error."""
        # Mock HTTP error
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = Exception("404 Not Found")
        mock_get.return_value = mock_response
        
        result = self.service._scrape_prices("http://test.com", "Test")
        
        self.assertEqual(result, {})
    
    def test_search_item_price_found(self):
        """Test searching for an item that exists."""
        # Mock the _scrape_prices method
        mock_prices = {
            'Milk (Regular, 1 Liter)': {
                'price': 5.50,
                'currency': 'AED',
                'source': 'Numbeo Dubai'
            }
        }
        
        with patch.object(self.service, '_scrape_prices', return_value=mock_prices):
            result = self.service.search_item_price('milk')
            
            self.assertIsNotNone(result)
            self.assertEqual(result['item'], 'milk')
            self.assertEqual(result['price'], 5.50)
            self.assertEqual(result['currency'], 'AED')
    
    def test_search_item_price_not_found(self):
        """Test searching for an item that doesn't exist."""
        # Mock empty prices
        with patch.object(self.service, '_scrape_prices', return_value={}):
            result = self.service.search_item_price('nonexistent_item')
            
            self.assertIsNone(result)
    
    def test_compare_prices(self):
        """Test price comparison functionality."""
        dubai_data = {'price': 10.0, 'currency': 'AED'}
        uae_data = {'price': 9.0, 'currency': 'AED'}
        
        result = self.service._compare_prices(dubai_data, uae_data)
        
        self.assertIsNotNone(result)
        self.assertEqual(result['dubai_price'], 10.0)
        self.assertEqual(result['uae_price'], 9.0)
        self.assertEqual(result['difference'], 1.0)
        self.assertEqual(result['percentage_difference'], 11.11)
        self.assertEqual(result['cheaper_location'], 'UAE Average')
    
    def test_compare_prices_missing_data(self):
        """Test price comparison with missing data."""
        # Test with None data
        result = self.service._compare_prices(None, {'price': 9.0})
        self.assertIsNone(result)
        
        result = self.service._compare_prices({'price': 10.0}, None)
        self.assertIsNone(result)
        
        # Test with both None
        result = self.service._compare_prices(None, None)
        self.assertIsNone(result)


class TestConfiguration(unittest.TestCase):
    """Test configuration loading."""
    
    def test_configuration_fallback(self):
        """Test that configuration falls back to defaults when imports fail."""
        # This tests the fallback behavior when config modules can't be imported
        service = StandaloneNumbeoService()
        
        # Should have default values
        self.assertEqual(service.dubai_url, "https://www.numbeo.com/food-prices/in/Dubai")
        self.assertEqual(service.rate_limit_delay, 2.0)
        self.assertEqual(service.request_timeout, 15)


if __name__ == '__main__':
    unittest.main()
