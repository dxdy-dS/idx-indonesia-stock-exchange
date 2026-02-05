#!/usr/bin/env python3
"""
Fetch and Export Stock Data from IDX

This script fetches various stock data from IDX and exports it to CSV or JSON format.

Usage:
    python fetch_stock_data.py --type gainers --limit 20 --output gainers.csv
    python fetch_stock_data.py --type top_value --limit 10 --format json
    python fetch_stock_data.py --type all --output stocks_data.json

Options:
    --type: Type of data to fetch (gainers, losers, volume, value, frequency, all)
    --limit: Number of stocks to fetch (default: 20)
    --format: Output format (csv, json) (default: csv)
    --output: Output file path
"""

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import List, Dict, Any

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

try:
    from idx_client import IDXClient, StockData
except ImportError:
    print("Error: idx_client.py not found in the same directory")
    sys.exit(1)


def stock_to_dict(stock: StockData) -> Dict[str, Any]:
    """Convert StockData to dictionary."""
    return {
        "code": stock.code,
        "price": stock.price,
        "change": stock.change,
        "percent": stock.percent,
        "volume": stock.volume,
        "value": stock.value,
        "frequency": stock.frequency,
        "is_gainer": stock.is_gainer,
        "is_loser": stock.is_loser
    }


def write_csv(data: List[Dict[str, Any]], filename: str):
    """Write data to CSV file."""
    if not data:
        print("No data to write")
        return
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    
    print(f"Data saved to {filename}")


def write_json(data: List[Dict[str, Any]], filename: str):
    """Write data to JSON file."""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"Data saved to {filename}")


def fetch_gainers(client: IDXClient, limit: int) -> List[Dict[str, Any]]:
    """Fetch top gainers."""
    print(f"Fetching top {limit} gainers...")
    stocks = client.get_top_gainers(limit=limit)
    return [stock_to_dict(s) for s in stocks]


def fetch_losers(client: IDXClient, limit: int) -> List[Dict[str, Any]]:
    """Fetch top losers (using gainers endpoint with negative values)."""
    print(f"Fetching top {limit} losers...")
    stocks = client.get_top_gainers(limit=limit)
    # Sort by percent ascending to get losers
    stocks_sorted = sorted(stocks, key=lambda x: x.percent)
    return [stock_to_dict(s) for s in stocks_sorted if s.is_loser][:limit]


def fetch_volume(client: IDXClient, limit: int) -> List[Dict[str, Any]]:
    """Fetch top volume stocks."""
    print(f"Fetching top {limit} stocks by volume...")
    stocks = client.get_top_volume(limit=limit)
    return [stock_to_dict(s) for s in stocks]


def fetch_value(client: IDXClient, limit: int) -> List[Dict[str, Any]]:
    """Fetch top value stocks."""
    print(f"Fetching top {limit} stocks by value...")
    stocks = client.get_top_value(limit=limit)
    return [stock_to_dict(s) for s in stocks]


def fetch_frequency(client: IDXClient, limit: int) -> List[Dict[str, Any]]:
    """Fetch most frequent stocks."""
    print(f"Fetching top {limit} stocks by frequency...")
    stocks = client.get_top_frequency(limit=limit)
    return [stock_to_dict(s) for s in stocks]


def fetch_all(client: IDXClient, limit: int) -> Dict[str, List[Dict[str, Any]]]:
    """Fetch all types of stock data."""
    return {
        "gainers": fetch_gainers(client, limit),
        "losers": fetch_losers(client, limit),
        "top_volume": fetch_volume(client, limit),
        "top_value": fetch_value(client, limit),
        "top_frequency": fetch_frequency(client, limit)
    }


def format_number(num: float) -> str:
    """Format large numbers for display."""
    if num >= 1e12:
        return f"{num/1e12:.2f}T"
    elif num >= 1e9:
        return f"{num/1e9:.2f}B"
    elif num >= 1e6:
        return f"{num/1e6:.2f}M"
    elif num >= 1e3:
        return f"{num/1e3:.2f}K"
    else:
        return f"{num:,.0f}"


def display_stocks(stocks: List[Dict[str, Any]], title: str):
    """Display stocks in a formatted table."""
    print(f"\n{title}")
    print("-" * 80)
    print(f"{'Code':<8} {'Price':>12} {'Change':>10} {'%':>8} {'Volume':>12} {'Value':>15} {'Freq':>8}")
    print("-" * 80)
    
    for s in stocks:
        change_sign = "+" if s['change'] > 0 else ""
        print(
            f"{s['code']:<8} "
            f"{s['price']:>12,.0f} "
            f"{change_sign}{s['change']:>9,.0f} "
            f"{change_sign}{s['percent']:>7.2f}% "
            f"{format_number(s['volume']):>12} "
            f"Rp {format_number(s['value']):>11} "
            f"{s['frequency']:>8,.0f}"
        )


def main():
    parser = argparse.ArgumentParser(
        description="Fetch and export stock data from IDX",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python fetch_stock_data.py --type gainers --limit 10
  python fetch_stock_data.py --type all --format json --output data.json
  python fetch_stock_data.py --type volume --limit 50 --output volume.csv
        """
    )
    
    parser.add_argument(
        "--type",
        choices=["gainers", "losers", "volume", "value", "frequency", "all"],
        default="gainers",
        help="Type of data to fetch (default: gainers)"
    )
    
    parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Number of stocks to fetch (default: 20)"
    )
    
    parser.add_argument(
        "--format",
        choices=["csv", "json"],
        default="csv",
        help="Output format (default: csv)"
    )
    
    parser.add_argument(
        "--output",
        help="Output file path (optional, displays to console if not provided)"
    )
    
    parser.add_argument(
        "--no-display",
        action="store_true",
        help="Don't display data to console"
    )
    
    args = parser.parse_args()
    
    # Initialize client
    client = IDXClient()
    
    # Fetch data based on type
    fetch_functions = {
        "gainers": fetch_gainers,
        "losers": fetch_losers,
        "volume": fetch_volume,
        "value": fetch_value,
        "frequency": fetch_frequency,
        "all": fetch_all
    }
    
    try:
        data = fetch_functions[args.type](client, args.limit)
    except Exception as e:
        print(f"Error fetching data: {e}")
        sys.exit(1)
    
    # Display data
    if not args.no_display and args.output is None:
        if args.type == "all":
            for key, stocks in data.items():
                display_stocks(stocks, f"\n{key.upper().replace('_', ' ')}")
        else:
            display_stocks(data, f"\n{args.type.upper()}")
    
    # Save to file if output specified
    if args.output:
        if args.format == "csv":
            if args.type == "all":
                # For "all" type with CSV, save each category separately
                base_name = Path(args.output).stem
                for key, stocks in data.items():
                    filename = f"{base_name}_{key}.csv"
                    write_csv(stocks, filename)
            else:
                write_csv(data, args.output)
        else:
            write_json(data, args.output)
    elif args.no_display:
        print("No output specified. Use --output or remove --no-display")


if __name__ == "__main__":
    main()
