#!/usr/bin/env python3
"""
Fetch and Export Market Calendar from IDX

This script fetches market calendar and corporate action schedule from IDX
and exports them to CSV or JSON format.

Usage:
    python fetch_calendar.py --date 20260205 --range d
    python fetch_calendar.py --code INET --date 20260205 --range d
    python fetch_calendar.py --range w --output weekly_calendar.csv
    python fetch_calendar.py --range m --search "dividend" --limit 20

Options:
    --date: Reference date in YYYYMMDD format (default: today)
    --range: Calendar range (d=day, w=week, m=month, default: m)
    --code: Filter by stock code (e.g., BBRI, INET)
    --search: Search keyword for filtering events
    --start: Starting index for pagination (default: 0)
    --limit: Number of results to return (default: 9999)
    --language: Language code (id-id or en-us, default: id-id)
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


def fetch_calendar(
    client: IDXClient,
    date: str,
    range_type: str,
    code: str,
    search: str,
    start: int,
    length: int,
    language: str
) -> List[Dict[str, Any]]:
    """Fetch market calendar data."""
    filters = []
    if code:
        filters.append(f"stock: {code}")
    if search:
        filters.append(f"search: {search}")
    if range_type:
        filters.append(f"range: {range_type}")
    
    filter_str = f" ({', '.join(filters)})" if filters else ""
    print(f"Fetching calendar for {date}{filter_str}...")
    
    response = client.get_market_calendar(
        date=date,
        range_type=range_type,
        code=code,
        search=search,
        start=start,
        length=length,
        language=language
    )
    
    # The API returns data in 'Results' key
    return response.get('Results', [])


def display_calendar(data: List[Dict[str, Any]], title: str = "Market Calendar"):
    """Display calendar events in a formatted table."""
    if not data:
        print("\nNo calendar events found for the specified criteria.")
        return
    
    print(f"\n{title}")
    print("=" * 110)
    print(f"{'#':<4} {'Date':<12} {'Code':<8} {'Event Type':<20} {'Step':<12} {'Description':<40}")
    print("-" * 110)
    
    for i, event in enumerate(data[:50], 1):  # Show first 50
        # Handle different field names from API
        event_date = format_date(event.get('start', event.get('Tanggal', event.get('date', ''))))
        code = event.get('title', event.get('KodeEmiten', event.get('code', '')))[:8]
        event_type = event.get('Jenis', event.get('JenisAgenda', ''))[:18]
        step = event.get('Step', '')[:10]
        desc = event.get('description', event.get('Keterangan', event.get('Agenda', '')))[:37]
        
        print(f"{i:<4} {event_date:<12} {code:<8} {event_type:<20} {step:<12} {desc:<40}")
    
    if len(data) > 50:
        print(f"\n... and {len(data) - 50} more")
    
    print("=" * 110)
    print(f"Total: {len(data)} events\n")


def display_summary(data: List[Dict[str, Any]]):
    """Display summary by event type."""
    if not data:
        return
    
    # Count by event type
    type_counts = {}
    step_counts = {}
    for event in data:
        event_type = event.get('Jenis', event.get('JenisAgenda', 'Unknown'))
        step = event.get('Step', 'Unknown')
        type_counts[event_type] = type_counts.get(event_type, 0) + 1
        step_counts[step] = step_counts.get(step, 0) + 1
    
    print("\nSummary by Event Type:")
    print("-" * 40)
    for event_type, count in sorted(type_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  {event_type}: {count}")
    
    print("\nSummary by Step:")
    print("-" * 40)
    for step, count in sorted(step_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  {step}: {count}")
    print()


def write_csv(data: List[Dict[str, Any]], filename: str):
    """Write calendar data to CSV file."""
    if not data:
        print("No data to write")
        return
    
    # Normalize field names (handle API response format)
    flat_data = []
    for event in data:
        flat_data.append({
            'Date': format_date(event.get('start', '')),
            'KodeEmiten': event.get('title', ''),
            'Jenis': event.get('Jenis', ''),
            'Step': event.get('Step', ''),
            'Description': event.get('description', ''),
            'Location': event.get('location', ''),
            'Year': event.get('Year', ''),
            'Month': event.get('MonthName', ''),
        })
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=flat_data[0].keys())
        writer.writeheader()
        writer.writerows(flat_data)
    
    print(f"Data saved to {filename}")


def write_json(data: List[Dict[str, Any]], filename: str):
    """Write calendar data to JSON file."""
    output = {
        "total": len(data),
        "dateGenerated": datetime.now().isoformat(),
        "events": data
    }
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"Data saved to {filename}")


def main():
    parser = argparse.ArgumentParser(
        description="Fetch and export market calendar from IDX",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Get today's calendar
  python fetch_calendar.py --date 20260205 --range d
  
  # Get calendar for specific stock
  python fetch_calendar.py --code INET --date 20260205 --range d
  
  # Get weekly calendar
  python fetch_calendar.py --range w --output weekly_calendar.csv
  
  # Get monthly calendar and search for dividends
  python fetch_calendar.py --range m --search "dividend" --limit 20
  
  # Get calendar for specific stock with date range
  python fetch_calendar.py --code BBRI --range m --date 20260201
        """
    )
    
    parser.add_argument(
        "--date",
        default=datetime.now().strftime('%Y%m%d'),
        help="Reference date in YYYYMMDD format (default: today)"
    )
    
    parser.add_argument(
        "--range",
        choices=["d", "w", "m"],
        default="m",
        help="Calendar range: d=day, w=week, m=month (default: m)"
    )
    
    parser.add_argument(
        "--code",
        help="Filter by stock code (e.g., BBRI, INET, TLKM)"
    )
    
    parser.add_argument(
        "--search",
        help="Search keyword for filtering events"
    )
    
    parser.add_argument(
        "--start",
        type=int,
        default=0,
        help="Starting index for pagination (default: 0)"
    )
    
    parser.add_argument(
        "--limit",
        type=int,
        default=9999,
        help="Number of results to return (default: 9999)"
    )
    
    parser.add_argument(
        "--language",
        choices=["id-id", "en-us"],
        default="id-id",
        help="Language code (default: id-id)"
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
        # Fetch calendar data
        data = fetch_calendar(
            client,
            date=args.date,
            range_type=args.range,
            code=args.code or "",
            search=args.search or "",
            start=args.start,
            length=args.limit,
            language=args.language
        )
        
        if not data:
            print("No calendar events found")
            sys.exit(0)
        
        # Display
        if not args.no_display:
            range_name = {"d": "Daily", "w": "Weekly", "m": "Monthly"}.get(args.range, "")
            stock_str = f" for {args.code}" if args.code else ""
            display_calendar(data, f"{range_name} Market Calendar{stock_str}")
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
