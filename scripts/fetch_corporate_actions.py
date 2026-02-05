#!/usr/bin/env python3
"""
Fetch and Export Corporate Actions from IDX

This script fetches corporate action history (stock splits, bonus shares, etc.)
from IDX and exports them to CSV or JSON format.

Note: The IDX API provides data for stock-related corporate actions 
(splits, bonus shares, rights issues) but NOT dividend details through this endpoint.

Usage:
    python fetch_corporate_actions.py --date-from 20240101 --date-to 20241231
    python fetch_corporate_actions.py --emiten BBRI --date-from 20200101
    python fetch_corporate_actions.py --type sahamBonus --output bonus_shares.csv
    python fetch_corporate_actions.py --upcoming

Options:
    --date-from: Start date in YYYYMMDD format
    --date-to: End date in YYYYMMDD format
    --emiten: Filter by stock code
    --type: Corporate action type (sahamBonus, stockSplit, etc.)
    --upcoming: Show upcoming corporate actions
"""

import argparse
import csv
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any, Optional

sys.path.insert(0, str(Path(__file__).parent))

try:
    from idx_client import IDXClient
except ImportError:
    print("Error: idx_client.py not found in the same directory")
    sys.exit(1)


# Mapping of action types from API to readable names
ACTION_TYPE_MAP = {
    'sahamBonus': 'Bonus Share',
    'stockSplit': 'Stock Split',
    'reverseStock': 'Reverse Stock Split',
    'rightsIssue': 'Rights Issue (HMETD)',
    'waran': 'Warrant',
    'dividend': 'Dividend',
    ' Dividen': 'Dividend',
}


def fetch_corporate_actions(
    client: IDXClient,
    date_from: str,
    date_to: str,
    ca_type: str = ""
) -> List[Dict[str, Any]]:
    """Fetch corporate action history."""
    print(f"Fetching corporate actions from {date_from} to {date_to}...")
    
    # Use longer delay for this endpoint
    original_delay = client.delay
    client.delay = 1.5
    
    try:
        response = client.get_issued_history(
            date_from=date_from,
            date_to=date_to,
            ca_type=ca_type,
            start=0,
            length=9999
        )
    finally:
        client.delay = original_delay
    
    return response.get('data', [])


def filter_by_emiten(data: List[Dict[str, Any]], emiten_code: str) -> List[Dict[str, Any]]:
    """Filter corporate actions by stock code."""
    code_upper = emiten_code.upper()
    return [d for d in data if d.get('KodeEmiten', '').upper() == code_upper]


def format_action_type(action_type: str) -> str:
    """Format action type to readable name."""
    if not action_type:
        return "Unknown"
    
    # Try exact match first
    if action_type in ACTION_TYPE_MAP:
        return ACTION_TYPE_MAP[action_type]
    
    # Try case-insensitive match
    for key, value in ACTION_TYPE_MAP.items():
        if key.lower() == action_type.lower():
            return value
    
    # Return as-is if no match
    return action_type


def format_date(date_str: str) -> str:
    """Format date string to readable format."""
    if not date_str:
        return "N/A"
    try:
        # Try ISO format first
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return dt.strftime('%Y-%m-%d')
    except:
        try:
            # Try YYYYMMDD format
            dt = datetime.strptime(date_str, '%Y%m%d')
            return dt.strftime('%Y-%m-%d')
        except:
            return date_str


def display_corporate_actions(data: List[Dict[str, Any]], title: str = "Corporate Actions"):
    """Display corporate actions in a formatted table."""
    if not data:
        print("\nNo corporate actions found for the specified criteria.")
        return
    
    print(f"\n{title}")
    print("=" * 100)
    print(f"{'#':<4} {'Code':<8} {'Type':<25} {'Date':<12} {'Shares Before':>15} {'Shares After':>15}")
    print("-" * 100)
    
    # Add note about warrant data
    has_warrant = any('waran' in str(d.get('JenisTindakan', '')).lower() for d in data[:5])
    if has_warrant:
        print("Note: For Warrant data, 'Shares Before' = Exercise Price, 'Shares After' = Shares Received")
        print("-" * 100)
    
    for i, d in enumerate(data[:50], 1):  # Show first 50
        ca_type = format_action_type(d.get('JenisTindakan', ''))
        ca_type = ca_type[:22] + "..." if len(ca_type) > 25 else ca_type
        
        date = format_date(d.get('TanggalPencatatan', ''))
        
        # Format share numbers
        shares_before = d.get('JumlahSaham', 0)
        shares_after = d.get('JumlahSahamSetelahTindakan', 0)
        is_warrant = 'waran' in str(d.get('JenisTindakan', '')).lower()
        
        if shares_before and shares_after:
            if is_warrant:
                # For warrants: before = exercise price, after = shares received
                ratio = shares_after / shares_before if shares_before > 0 else 0
                shares_str = f"Rp{shares_before:,.0f}" if shares_before < 10000 else f"{shares_before:,.0f}"
                after_str = f"{shares_after/1e9:.2f}B sh"
            else:
                # For stock splits/bonus: show share counts
                ratio = shares_after / shares_before if shares_before > 0 else 0
                if shares_before >= 1e9:
                    shares_str = f"{shares_before/1e9:.2f}B"
                elif shares_before >= 1e6:
                    shares_str = f"{shares_before/1e6:.2f}M"
                else:
                    shares_str = f"{shares_before:,.0f}"
                
                if shares_after >= 1e9:
                    after_str = f"{shares_after/1e9:.2f}B ({ratio:.2f}x)"
                elif shares_after >= 1e6:
                    after_str = f"{shares_after/1e6:.2f}M ({ratio:.2f}x)"
                else:
                    after_str = f"{shares_after:,.0f} ({ratio:.2f}x)"
        else:
            shares_str = "N/A"
            after_str = "N/A"
        
        print(f"{i:<4} {d.get('KodeEmiten', ''):<8} {ca_type:<25} {date:<12} {shares_str:>15} {after_str:>15}")
    
    if len(data) > 50:
        print(f"\n... and {len(data) - 50} more")
    
    print("=" * 100)
    print(f"Total: {len(data)} corporate actions\n")


def display_summary(data: List[Dict[str, Any]]):
    """Display summary by action type."""
    if not data:
        return
    
    # Count by type
    type_counts = {}
    for d in data:
        action_type = format_action_type(d.get('JenisTindakan', 'Unknown'))
        type_counts[action_type] = type_counts.get(action_type, 0) + 1
    
    print("\nSummary by Action Type:")
    print("-" * 40)
    for action_type, count in sorted(type_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {action_type}: {count}")
    print()


def write_csv(data: List[Dict[str, Any]], filename: str):
    """Write corporate actions to CSV file."""
    if not data:
        print("No data to write")
        return
    
    # Flatten data with proper field mapping
    flat_data = []
    for d in data:
        flat_data.append({
            'KodeEmiten': d.get('KodeEmiten', ''),
            'JenisTindakan': format_action_type(d.get('JenisTindakan', '')),
            'TanggalPencatatan': format_date(d.get('TanggalPencatatan', '')),
            'JumlahSaham': d.get('JumlahSaham', 0),
            'JumlahSahamSetelahTindakan': d.get('JumlahSahamSetelahTindakan', 0),
        })
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=flat_data[0].keys())
        writer.writeheader()
        writer.writerows(flat_data)
    
    print(f"Data saved to {filename}")


def write_json(data: List[Dict[str, Any]], filename: str):
    """Write corporate actions to JSON file."""
    output = {
        "total": len(data),
        "dateGenerated": datetime.now().isoformat(),
        "actions": data
    }
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"Data saved to {filename}")


def main():
    parser = argparse.ArgumentParser(
        description="Fetch and export corporate actions from IDX",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python fetch_corporate_actions.py --date-from 20240101 --date-to 20241231
  python fetch_corporate_actions.py --emiten BBRI --date-from 20200101
  python fetch_corporate_actions.py --type sahamBonus --output bonus_shares.csv
  python fetch_corporate_actions.py --upcoming

Note: This endpoint provides stock-related corporate actions (splits, bonus shares, 
rights issues). For dividend information, check company announcements instead.
        """
    )
    
    parser.add_argument(
        "--date-from",
        help="Start date in YYYYMMDD format"
    )
    
    parser.add_argument(
        "--date-to",
        help="End date in YYYYMMDD format"
    )
    
    parser.add_argument(
        "--emiten",
        help="Filter by stock code"
    )
    
    parser.add_argument(
        "--type",
        help="Corporate action type (sahamBonus, stockSplit, rightsIssue, etc.)"
    )
    
    parser.add_argument(
        "--upcoming",
        action="store_true",
        help="Show upcoming corporate actions (next 90 days)"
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
    
    # Determine date range
    if args.upcoming:
        today = datetime.now()
        date_from = today.strftime('%Y%m%d')
        date_to = (today + timedelta(days=90)).strftime('%Y%m%d')
    else:
        if not args.date_from or not args.date_to:
            # Default to last 1 year
            today = datetime.now()
            date_to = today.strftime('%Y%m%d')
            date_from = (today - timedelta(days=365)).strftime('%Y%m%d')
        else:
            date_from = args.date_from
            date_to = args.date_to
    
    # Initialize client
    client = IDXClient()
    
    try:
        # Fetch corporate actions
        data = fetch_corporate_actions(
            client,
            date_from=date_from,
            date_to=date_to,
            ca_type=args.type or ""
        )
        
        if not data:
            print("No corporate actions found")
            sys.exit(0)
        
        # Filter by emiten if specified
        if args.emiten:
            data = filter_by_emiten(data, args.emiten)
            print(f"After filtering by {args.emiten}: {len(data)} actions")
        
        # Display
        if not args.no_display:
            display_corporate_actions(data)
            display_summary(data)
        
        # Save
        if args.output:
            if args.format == "csv":
                write_csv(data, args.output)
            else:
                write_json(data, args.output)
        elif args.no_display:
            print("No output specified. Use --output or remove --no-display")
    
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
