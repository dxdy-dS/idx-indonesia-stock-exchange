"""
IDX Indonesia Stock Exchange API Scripts

This package provides Python scripts and a client library for interacting
with the Indonesia Stock Exchange (IDX/Bursa Efek Indonesia) public API.

Modules:
    idx_client: Main client class for IDX API
    fetch_stock_data: Fetch and export stock market data
    fetch_announcements: Fetch company announcements
    fetch_index_chart: Fetch and visualize index charts
    market_screener: Screen stocks based on various criteria

Example:
    from scripts.idx_client import IDXClient
    
    client = IDXClient()
    indices = client.get_index_list()
"""

__version__ = "1.0.0"
__author__ = "AI Assistant"

from .idx_client import IDXClient, StockData, IndexData

__all__ = ['IDXClient', 'StockData', 'IndexData']
