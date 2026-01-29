"""
Data sources module for various grocery store APIs.
"""

from .wowdeals import WoWDealsService
from .d4d import D4DService
from .clicoffer import ClicOfferService
from .leaflet import LeafletService
from .two_gis import TwoGISService

__all__ = [
    'WoWDealsService',
    'D4DService',
    'ClicOfferService',
    'LeafletService',
    'TwoGISService'
]
