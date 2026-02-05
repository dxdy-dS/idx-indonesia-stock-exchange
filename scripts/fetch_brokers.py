#!/usr/bin/env python3
"""
Fetch and Export Broker/Exchange Member Data from IDX

This script fetches broker/exchange member information from IDX and 
exports them to CSV or JSON format.

Usage:
    python fetch_brokers.py --output brokers.csv
    python fetch_brokers.py --format json --output brokers.json
    python fetch_brokers.py --search "BCA"

Options:
    --output: Output file path
    --format: Output format (csv, json) (default: csv)
    --search: Filter brokers by name or code
"""

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional

sys.path.insert(0, str(Path(__file__).parent))

try:
    from idx_client import IDXClient
except ImportError:
    print("Error: idx_client.py not found in the same directory")
    sys.exit(1)


def fetch_brokers(client: IDXClient) -> List[Dict[str, Any]]:
    """Fetch all broker data."""
    print("Fetching broker/exchange member data...")
    response = client.get_brokers(start=0, length=9999)
    return response.get('data', [])


def filter_brokers(
    brokers: List[Dict[str, Any]],
    keyword: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Filter brokers by keyword."""
    if not keyword:
        return brokers
    
    keyword_lower = keyword.lower()
    return [
        b for b in brokers
        if keyword_lower in b.get('Name', '').lower()
        or keyword_lower in b.get('Code', '').lower()
    ]


def display_brokers(brokers: List[Dict[str, Any]]):
    """Display brokers in a formatted table."""
    print("\n" + "=" * 90)
    print(f"{'#':<4} {'Code':<8} {'Name':<50} {'License':<25}")
    print("=" * 90)
    
    for i, b in enumerate(brokers, 1):
        name = b.get('Name', '')[:47] + "..." if len(b.get('Name', '')) > 50 else b.get('Name', '')
        license_str = b.get('License', '')[:22] + "..." if len(b.get('License', '')) > 25 else b.get('License', '')
        print(f"{i:<4} {b.get('Code', ''):<8} {name:<50} {license_str:<25}")
    
    print("=" * 90)
    print(f"Total: {len(brokers)} brokers/exchange members\n")


def write_csv(brokers: List[Dict[str, Any]], filename: str):
    """Write broker data to CSV file."""
    if not brokers:
        print("No data to write")
        return
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['Code', 'Name', 'License'])
        writer.writeheader()
        writer.writerows(brokers)
    
    print(f"Data saved to {filename}")


def write_json(brokers: List[Dict[str, Any]], filename: str):
    """Write broker data to JSON file."""
    output = {
        "total": len(brokers),
        "brokers": brokers
    }
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"Data saved to {filename}")


def main():
    parser = argparse.ArgumentParser(
        description="Fetch and export broker/exchange member data from IDX",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python fetch_brokers.py --output brokers.csv
  python fetch_brokers.py --format json --output brokers.json
  python fetch_brokers.py --search "BCA"
        """
    )
    
    parser.add_argument(
        "--search",
        help="Filter brokers by name or code"
    )
    
    parser.add_argument(
        "--format",
        choices=["csv", "json"],
        default="csv",
        help="Output format (default: csv)"
    )
    
    parser.add_argument(
        "--output",
        help="Output file path"
    )
    
    parser.add_argument(
        "--no-display",
        action="store_true",
        help="Don't display data to console"
    )
    
    args = parser.parse_args()
    
    # Initialize client
    client = IDXClient()
    
    try:
        # Fetch brokers
        brokers = fetch_brokers(client)
        
        if not brokers:
            print("No broker data available")
            sys.exit(1)
        
        # Filter if needed
        if args.search:
            brokers = filter_brokers(brokers, keyword=args.search)
            print(f"After filtering: {len(brokers)} brokers")
        
        # Display
        if not args.no_display:
            display_brokers(brokers)
        
        # Save
        if args.output:
            if args.format == "csv":
                write_csv(brokers, args.output)
            else:
                write_json(brokers, args.output)
        elif args.no_display:
            print("No output specified. Use --output or remove --no-display")
    
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
