"""
Presentation layer containing GUI, CLI, and API interfaces.
"""

from .gui import MainWindow, create_main_window

__all__ = [
    # GUI Components
    'MainWindow',
    'create_main_window'
]
