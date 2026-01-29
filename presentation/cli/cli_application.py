"""
CLI application for the modular Grocery Price Tracker.
"""

import asyncio
import sys
import argparse
from typing import Dict, Any, List

try:
    from core.config import ConfigManager
    from application.use_cases import SearchPricesUseCase
    from services.search import AsyncSearchService
    from services.search.necessities_search import NecessitiesSearchService
except ImportError:
    # Fallback for direct execution
    ConfigManager = None
    SearchPricesUseCase = None
    AsyncSearchService = None
    NecessitiesSearchService = None

class CLIApplication:
    """Command-line interface application."""
    
    def __init__(self):
        self.config_manager = ConfigManager()
        self.config = self.config_manager.get_config()
        self.search_service = AsyncSearchService()
        self.necessities_service = NecessitiesSearchService()
    
    async def run(self, args: Dict[str, Any]) -> None:
        """Run the CLI application."""
        command = args.get('command')
        
        if command == 'search':
            await self.search_command(args)
        elif command == 'compare':
            await self.compare_command(args)
        elif command == 'necessities':
            await self.necessities_command()
        else:
            self.show_help()
    
    async def search_command(self, args: Dict[str, Any]) -> None:
        """Handle search command."""
        item_name = args.get('item')
        if not item_name:
            print("Error: Item name is required")
            return
        
        print(f"🔍 Searching for: {item_name}")
        print("-" * 40)
        
        try:
            async with self.search_service:
                results = await self.search_service.search_prices(item_name)
                
                if results:
                    print(f"✅ Found {len(results)} results:\n")
                    
                    for i, result in enumerate(results[:10], 1):
                        print(f"  {i}. {result.item_name}")
                        print(f"     Store: {result.store}")
                        print(f"     Price: AED {result.price:.2f}")
                        print(f"     URL: {result.url}")
                        print()
                    
                    if len(results) > 10:
                        print(f"... and {len(results) - 10} more results")
                    
                    # Show cheapest
                    cheapest = results[0]
                    print(f"💰 Cheapest: {cheapest.item_name} at {cheapest.store} - AED {cheapest.price:.2f}")
                    
                else:
                    print("❌ No results found")
                    
        except Exception as e:
            print(f"❌ Search error: {e}")
    
    async def compare_command(self, args: Dict[str, Any]) -> None:
        """Handle compare command."""
        items = args.get('items', [])
        if not items:
            print("Error: Items to compare are required")
            return
        
        print(f"🔍 Comparing prices for: {', '.join(items)}")
        print("=" * 50)
        
        try:
            async with self.search_service:
                # Search for all items
                all_results = {}
                for item in items:
                    results = await self.search_service.search_prices(item)
                    all_results[item] = results
                
                # Show comparison
                for item, results in all_results.items():
                    print(f"\n📦 {item}:")
                    if results:
                        cheapest = results[0]
                        print(f"   Cheapest: {cheapest.store} - AED {cheapest.price:.2f}")
                        
                        if len(results) > 1:
                            print(f"   Most expensive: {results[-1].store} - AED {results[-1].price:.2f}")
                            print(f"   Price range: AED {cheapest.price:.2f} - AED {results[-1].price:.2f}")
                    else:
                        print("   No results found")
                
                # Calculate total for cheapest options
                total_cost = 0
                print(f"\n💰 Shopping List (Cheapest Options):")
                for item, results in all_results.items():
                    if results:
                        cheapest = results[0]
                        print(f"   {item}: {cheapest.store} - AED {cheapest.price:.2f}")
                        total_cost += cheapest.price
                
                print(f"\n💰 Total estimated cost: AED {total_cost:.2f}")
                
        except Exception as e:
            print(f"❌ Comparison error: {e}")
    
    async def necessities_command(self) -> None:
        """Handle necessities command."""
        print("🛒 Searching for Basic Necessities")
        print("=" * 50)
        
        try:
            results = await self.necessities_service.search_all_necessities()
            
            total_items = len(results)
            successful_items = len([r for r in results.values() if r.get('success', False)])
            
            print(f"📊 Summary:")
            print(f"   Total items: {total_items}")
            print(f"   Found prices: {successful_items}")
            print(f"   Success rate: {successful_items/total_items*100:.1f}%")
            print()
            
            # Generate shopping list
            shopping_list = await self.necessities_service.generate_shopping_list(results)
            
            if shopping_list:
                total_cost = sum(item['price'] for item in shopping_list)
                
                print("🛒 Shopping List (Cheapest Options):")
                current_category = ''
                
                for i, item in enumerate(shopping_list, 1):
                    if item['category'] != current_category:
                        current_category = item['category']
                        print(f"\n📦 {current_category.title()}:")
                    
                    print(f"  {i:2d}. {item['name']:20s} - {item['store']:15s} - AED {item['price']:6.2f}")
                
                print(f"\n💰 Total estimated cost: AED {total_cost:.2f}")
            else:
                print("❌ No shopping list generated")
                
        except Exception as e:
            print(f"❌ Necessities search error: {e}")
    
    def show_help(self) -> None:
        """Show help information."""
        print("Grocery Price Tracker CLI")
        print("=" * 30)
        print()
        print("Commands:")
        print("  search <item>     - Search for prices of an item")
        print("  compare <items>   - Compare prices of multiple items")
        print("  necessities      - Search for basic necessities")
        print()
        print("Examples:")
        print("  python main.py --mode cli --search milk")
        print("  python main.py --mode cli --compare milk eggs bread")
        print("  python main.py --mode cli --necessities")
        print()
        print("Options:")
        print("  --stores <list>  - Search specific stores only")
        print("  --debug          - Enable debug mode")
