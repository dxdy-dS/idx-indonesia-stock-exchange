#!/usr/bin/env python3
"""
Fetch and Visualize IDX Index Chart Data

This script fetches historical chart data for IDX market indices and 
can export or visualize the data.

Usage:
    python fetch_index_chart.py --index COMPOSITE --period 1M
    python fetch_index_chart.py --index LQ45 --period 1Y --output chart.json
    python fetch_index_chart.py --index COMPOSITE --period 1D --plot
    python fetch_index_chart.py --list-indices

Options:
    --index: Index code (COMPOSITE, LQ45, JII70, etc.)
    --period: Time period (1D, 1W, 1M, 3M, 6M, 1Y, 5Y)
    --format: Output format (json, csv)
    --output: Output file path
    --plot: Display chart plot (requires matplotlib)
"""

import argparse
import csv
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

sys.path.insert(0, str(Path(__file__).parent))

try:
    from idx_client import IDXClient
except ImportError:
    print("Error: idx_client.py not found in the same directory")
    sys.exit(1)


def timestamp_to_datetime(timestamp_ms: int) -> datetime:
    """Convert millisecond timestamp to datetime."""
    return datetime.fromtimestamp(timestamp_ms / 1000)


def fetch_chart_data(
    client: IDXClient,
    index_code: str,
    period: str
) -> Dict[str, Any]:
    """Fetch chart data for a specific index."""
    print(f"Fetching {period} chart data for {index_code}...")
    
    try:
        data = client.get_index_chart(index_code=index_code, period=period)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error fetching chart data: {e}")
        sys.exit(1)
    
    return data


def parse_chart_data(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Parse chart data into list of data points."""
    chart_data = data.get('ChartData', [])
    
    parsed = []
    for point in chart_data:
        parsed_point = {
            'timestamp': point.get('Date'),
            'datetime': timestamp_to_datetime(point.get('Date', 0)).isoformat(),
            'label': point.get('XLabel', ''),
            'close': point.get('Close', 0),
        }
        # Add optional fields if present
        if 'Open' in point:
            parsed_point['open'] = point['Open']
        if 'High' in point:
            parsed_point['high'] = point['High']
        if 'Low' in point:
            parsed_point['low'] = point['Low']
        if 'Volume' in point:
            parsed_point['volume'] = point['Volume']
        
        parsed.append(parsed_point)
    
    return parsed


def calculate_statistics(data_points: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Calculate statistics from chart data."""
    if not data_points:
        return {}
    
    closes = [p['close'] for p in data_points]
    
    return {
        'first_value': closes[0],
        'last_value': closes[-1],
        'min_value': min(closes),
        'max_value': max(closes),
        'avg_value': sum(closes) / len(closes),
        'change': closes[-1] - closes[0],
        'change_percent': ((closes[-1] - closes[0]) / closes[0]) * 100 if closes[0] else 0,
        'data_points': len(closes)
    }


def write_csv(data: List[Dict[str, Any]], filename: str):
    """Write chart data to CSV file."""
    if not data:
        print("No data to write")
        return
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    
    print(f"Data saved to {filename}")


def write_json(data: List[Dict[str, Any]], filename: str, stats: Optional[Dict] = None):
    """Write chart data to JSON file."""
    output = {
        'chart_data': data,
        'statistics': stats
    }
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"Data saved to {filename}")


def plot_chart(data_points: List[Dict[str, Any]], index_code: str, period: str):
    """Plot chart using matplotlib."""
    try:
        import matplotlib.pyplot as plt
        import matplotlib.dates as mdates
    except ImportError:
        print("Error: matplotlib is required for plotting.")
        print("Install it with: pip install matplotlib")
        sys.exit(1)
    
    dates = [timestamp_to_datetime(p['timestamp']) for p in data_points]
    closes = [p['close'] for p in data_points]
    
    plt.figure(figsize=(12, 6))
    plt.plot(dates, closes, linewidth=1.5, color='#2E86AB')
    plt.fill_between(dates, closes, alpha=0.3, color='#2E86AB')
    
    plt.title(f'{index_code} Index - {period}', fontsize=14, fontweight='bold')
    plt.xlabel('Date/Time', fontsize=12)
    plt.ylabel('Index Value', fontsize=12)
    plt.grid(True, alpha=0.3)
    
    # Format x-axis
    if period == '1D':
        plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
        plt.gca().xaxis.set_major_locator(mdates.HourLocator(interval=1))
    else:
        plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        plt.gca().xaxis.set_major_locator(mdates.DayLocator(interval=5))
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


def display_summary(data_points: List[Dict[str, Any]], stats: Dict[str, Any]):
    """Display chart data summary."""
    print("\n" + "=" * 60)
    print("CHART DATA SUMMARY")
    print("=" * 60)
    print(f"Data points: {stats['data_points']}")
    print(f"First value: {stats['first_value']:,.2f}")
    print(f"Last value:  {stats['last_value']:,.2f}")
    print(f"Min value:   {stats['min_value']:,.2f}")
    print(f"Max value:   {stats['max_value']:,.2f}")
    print(f"Avg value:   {stats['avg_value']:,.2f}")
    
    change_sign = "+" if stats['change'] >= 0 else ""
    print(f"\nChange: {change_sign}{stats['change']:,.2f} ({change_sign}{stats['change_percent']:.2f}%)")
    print("=" * 60)
    
    # Show sample data points
    print("\nFirst 5 data points:")
    print("-" * 60)
    for p in data_points[:5]:
        print(f"  {p['label']:<10} {p['datetime']:<20} {p['close']:>12,.2f}")
    
    if len(data_points) > 10:
        print("  ...")
        print("\nLast 5 data points:")
        print("-" * 60)
        for p in data_points[-5:]:
            print(f"  {p['label']:<10} {p['datetime']:<20} {p['close']:>12,.2f}")


def main():
    parser = argparse.ArgumentParser(
        description="Fetch and visualize IDX index chart data",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python fetch_index_chart.py --index COMPOSITE --period 1M
  python fetch_index_chart.py --index LQ45 --period 1Y --output lq45.json
  python fetch_index_chart.py --index COMPOSITE --period 1D --plot
  python fetch_index_chart.py --list-indices
        """
    )
    
    parser.add_argument(
        "--index",
        default="COMPOSITE",
        help="Index code (default: COMPOSITE)"
    )
    
    parser.add_argument(
        "--period",
        default="1M",
        choices=["1D", "1W", "1M", "3M", "6M", "1Y", "5Y"],
        help="Time period (default: 1M)"
    )
    
    parser.add_argument(
        "--format",
        choices=["json", "csv"],
        default="json",
        help="Output format (default: json)"
    )
    
    parser.add_argument(
        "--output",
        help="Output file path"
    )
    
    parser.add_argument(
        "--plot",
        action="store_true",
        help="Display chart plot (requires matplotlib)"
    )
    
    parser.add_argument(
        "--list-indices",
        action="store_true",
        help="List available index codes"
    )
    
    parser.add_argument(
        "--no-summary",
        action="store_true",
        help="Don't display summary"
    )
    
    args = parser.parse_args()
    
    # List indices if requested
    if args.list_indices:
        print("\nAvailable Index Codes:")
        print("-" * 40)
        client = IDXClient()
        for code in client.INDEX_CODES:
            print(f"  - {code}")
        print()
        return
    
    # Initialize client
    client = IDXClient()
    
    # Fetch chart data
    raw_data = fetch_chart_data(client, args.index, args.period)
    data_points = parse_chart_data(raw_data)
    
    if not data_points:
        print("No chart data available")
        sys.exit(1)
    
    # Calculate statistics
    stats = calculate_statistics(data_points)
    
    # Display summary
    if not args.no_summary:
        display_summary(data_points, stats)
    
    # Plot if requested
    if args.plot:
        plot_chart(data_points, args.index, args.period)
    
    # Save to file if output specified
    if args.output:
        if args.format == "csv":
            write_csv(data_points, args.output)
        else:
            write_json(data_points, args.output, stats)


if __name__ == "__main__":
    main()
