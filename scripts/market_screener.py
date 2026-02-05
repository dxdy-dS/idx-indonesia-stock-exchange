#!/usr/bin/env python3
"""
IDX Market Screener

A stock screening tool that fetches multiple data sources from IDX and 
allows filtering stocks based on various criteria.

Usage:
    python market_screener.py --min-volume 1000000 --min-change 2
    python market_screener.py --gainers-only --min-frequency 1000
    python market_screener.py --price-range 100 1000 --output results.csv
    python market_screener.py --most-active --limit 50

Options:
    --gainers-only: Show only gaining stocks
    --losers-only: Show only losing stocks
    --min-change: Minimum percentage change
    --max-change: Maximum percentage change
    --min-volume: Minimum trading volume
    --min-value: Minimum trading value
    --min-frequency: Minimum trading frequency
    --price-range: Price range (min max)
    --most-active: Show most active stocks by frequency
"""

import argparse
import csv
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import List, Optional, Callable

sys.path.insert(0, str(Path(__file__).parent))

try:
    from idx_client import IDXClient, StockData
except ImportError:
    print("Error: idx_client.py not found in the same directory")
    sys.exit(1)


def fetch_all_stocks(client: IDXClient, limit: int = 100) -> List[StockData]:
    """Fetch stocks from multiple endpoints and merge."""
    print(f"Fetching stock data from multiple sources...")
    
    all_stocks = {}
    
    # Fetch from different endpoints
    try:
        for stock in client.get_top_gainers(limit=limit):
            all_stocks[stock.code] = stock
    except Exception as e:
        print(f"Warning: Error fetching gainers: {e}")
    
    try:
        for stock in client.get_top_volume(limit=limit):
            if stock.code not in all_stocks:
                all_stocks[stock.code] = stock
    except Exception as e:
        print(f"Warning: Error fetching volume leaders: {e}")
    
    try:
        for stock in client.get_top_value(limit=limit):
            if stock.code not in all_stocks:
                all_stocks[stock.code] = stock
    except Exception as e:
        print(f"Warning: Error fetching value leaders: {e}")
    
    try:
        for stock in client.get_top_frequency(limit=limit):
            if stock.code not in all_stocks:
                all_stocks[stock.code] = stock
    except Exception as e:
        print(f"Warning: Error fetching frequent traders: {e}")
    
    return list(all_stocks.values())


def apply_filters(
    stocks: List[StockData],
    gainers_only: bool = False,
    losers_only: bool = False,
    min_change: Optional[float] = None,
    max_change: Optional[float] = None,
    min_volume: Optional[float] = None,
    min_value: Optional[float] = None,
    min_frequency: Optional[float] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None
) -> List[StockData]:
    """Apply filters to stock list."""
    
    filters: List[Callable[[StockData], bool]] = []
    
    if gainers_only:
        filters.append(lambda s: s.is_gainer)
    
    if losers_only:
        filters.append(lambda s: s.is_loser)
    
    if min_change is not None:
        filters.append(lambda s: s.percent >= min_change)
    
    if max_change is not None:
        filters.append(lambda s: s.percent <= max_change)
    
    if min_volume is not None:
        filters.append(lambda s: s.volume >= min_volume)
    
    if min_value is not None:
        filters.append(lambda s: s.value >= min_value)
    
    if min_frequency is not None:
        filters.append(lambda s: s.frequency >= min_frequency)
    
    if min_price is not None:
        filters.append(lambda s: s.price >= min_price)
    
    if max_price is not None:
        filters.append(lambda s: s.price <= max_price)
    
    filtered = stocks
    for f in filters:
        filtered = [s for s in filtered if f(s)]
    
    return filtered


def sort_stocks(stocks: List[StockData], sort_by: str = "percent") -> List[StockData]:
    """Sort stocks by specified field."""
    sort_keys = {
        "percent": lambda s: s.percent,
        "volume": lambda s: s.volume,
        "value": lambda s: s.value,
        "frequency": lambda s: s.frequency,
        "price": lambda s: s.price,
        "change": lambda s: s.change,
        "code": lambda s: s.code
    }
    
    key_func = sort_keys.get(sort_by, sort_keys["percent"])
    reverse = sort_by != "code"  # Ascending for code, descending for others
    
    return sorted(stocks, key=key_func, reverse=reverse)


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


def display_stocks(stocks: List[StockData], title: str = "Screening Results"):
    """Display stocks in a formatted table."""
    if not stocks:
        print("\nNo stocks match the criteria.")
        return
    
    print(f"\n{title}")
    print("=" * 95)
    print(f"{'Rank':<6} {'Code':<8} {'Price':>12} {'Change':>10} {'%':>8} {'Volume':>12} {'Value':>15} {'Freq':>10}")
    print("-" * 95)
    
    for i, s in enumerate(stocks, 1):
        change_sign = "+" if s.change > 0 else ""
        print(
            f"{i:<6} "
            f"{s.code:<8} "
            f"Rp{s.price:>10,.0f} "
            f"{change_sign}{s.change:>9,.0f} "
            f"{change_sign}{s.percent:>7.2f}% "
            f"{format_number(s.volume):>12} "
            f"Rp{format_number(s.value):>13} "
            f"{s.frequency:>10,.0f}"
        )
    
    print("=" * 95)
    print(f"Total: {len(stocks)} stocks\n")


def write_csv(stocks: List[StockData], filename: str):
    """Write stocks to CSV file."""
    if not stocks:
        print("No data to write")
        return
    
    data = [asdict(s) for s in stocks]
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    
    print(f"Results saved to {filename}")


def write_json(stocks: List[StockData], filename: str):
    """Write stocks to JSON file."""
    data = [asdict(s) for s in stocks]
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"Results saved to {filename}")


def main():
    parser = argparse.ArgumentParser(
        description="Screen stocks from IDX based on various criteria",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python market_screener.py --gainers-only --min-change 5
  python market_screener.py --min-volume 1000000 --min-frequency 1000
  python market_screener.py --price-range 100 1000 --min-change 2
  python market_screener.py --most-active --limit 30
  python market_screener.py --losers-only --max-change -5 --limit 20
        """
    )
    
    # Filter options
    filter_group = parser.add_argument_group('Filter Options')
    
    filter_group.add_argument(
        "--gainers-only",
        action="store_true",
        help="Show only gaining stocks"
    )
    
    filter_group.add_argument(
        "--losers-only",
        action="store_true",
        help="Show only losing stocks"
    )
    
    filter_group.add_argument(
        "--min-change",
        type=float,
        help="Minimum percentage change"
    )
    
    filter_group.add_argument(
        "--max-change",
        type=float,
        help="Maximum percentage change"
    )
    
    filter_group.add_argument(
        "--min-volume",
        type=float,
        help="Minimum trading volume"
    )
    
    filter_group.add_argument(
        "--min-value",
        type=float,
        help="Minimum trading value (in IDR)"
    )
    
    filter_group.add_argument(
        "--min-frequency",
        type=float,
        help="Minimum trading frequency (number of trades)"
    )
    
    filter_group.add_argument(
        "--price-range",
        nargs=2,
        type=float,
        metavar=('MIN', 'MAX'),
        help="Price range (min max)"
    )
    
    # Output options
    output_group = parser.add_argument_group('Output Options')
    
    output_group.add_argument(
        "--limit",
        type=int,
        default=100,
        help="Maximum number of stocks to fetch (default: 100)"
    )
    
    output_group.add_argument(
        "--sort-by",
        choices=["percent", "volume", "value", "frequency", "price", "change", "code"],
        default="percent",
        help="Sort results by field (default: percent)"
    )
    
    output_group.add_argument(
        "--most-active",
        action="store_true",
        help="Show most active stocks (sorted by frequency)"
    )
    
    output_group.add_argument(
        "--output",
        help="Output file path"
    )
    
    output_group.add_argument(
        "--format",
        choices=["csv", "json"],
        default="csv",
        help="Output format (default: csv)"
    )
    
    output_group.add_argument(
        "--no-display",
        action="store_true",
        help="Don't display results to console"
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.gainers_only and args.losers_only:
        print("Error: Cannot use both --gainers-only and --losers-only")
        sys.exit(1)
    
    # Initialize client
    client = IDXClient()
    
    # Fetch stocks
    stocks = fetch_all_stocks(client, limit=args.limit)
    
    if not stocks:
        print("No stock data available")
        sys.exit(1)
    
    print(f"Fetched {len(stocks)} unique stocks")
    
    # Apply filters
    price_range = args.price_range
    min_price = price_range[0] if price_range else None
    max_price = price_range[1] if price_range else None
    
    filtered = apply_filters(
        stocks,
        gainers_only=args.gainers_only,
        losers_only=args.losers_only,
        min_change=args.min_change,
        max_change=args.max_change,
        min_volume=args.min_volume,
        min_value=args.min_value,
        min_frequency=args.min_frequency,
        min_price=min_price,
        max_price=max_price
    )
    
    print(f"After filtering: {len(filtered)} stocks")
    
    # Sort results
    sort_by = "frequency" if args.most_active else args.sort_by
    sorted_stocks = sort_stocks(filtered, sort_by=sort_by)
    
    # Display results
    if not args.no_display:
        title = "Market Screening Results"
        if args.gainers_only:
            title = "Gaining Stocks"
        elif args.losers_only:
            title = "Losing Stocks"
        elif args.most_active:
            title = "Most Active Stocks"
        
        display_stocks(sorted_stocks, title=title)
    
    # Save to file if output specified
    if args.output:
        if args.format == "csv":
            write_csv(sorted_stocks, args.output)
        else:
            write_json(sorted_stocks, args.output)
    elif args.no_display:
        print("No output specified. Use --output or remove --no-display")


if __name__ == "__main__":
    main()
