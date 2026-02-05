#!/usr/bin/env python3
"""
Fetch and Export Company Announcements from IDX

This script fetches company announcements and disclosures from IDX and 
exports them to CSV or JSON format.

Usage:
    python fetch_announcements.py --limit 50 --output announcements.csv
    python fetch_announcements.py --emiten BBRI --date-from 20240101 --date-to 20241231
    python fetch_announcements.py --search "dividend" --limit 20
    python fetch_announcements.py --keyword "INET" --limit 10
    python fetch_announcements.py --language en-us --format json

Options:
    --limit: Number of announcements to fetch (default: 20)
    --emiten: Filter by specific stock code (e.g., BBRI, TLKM)
    --date-from: Start date in YYYYMMDD format (default: 19010101)
    --date-to: End date in YYYYMMDD format (default: today)
    --search: Search in title/subject (client-side filtering)
    --keyword: Search keyword for API-side filtering
    --language: Language code (id-id or en-us, default: id-id)
    --format: Output format (csv, json, markdown) (default: csv)
    --output: Output file path
"""

import argparse
import csv
import json
import re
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


def clean_text(text: str) -> str:
    """Clean and normalize text."""
    if not text:
        return ""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def format_date(date_str: str) -> str:
    """Format ISO date string to readable format."""
    try:
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except:
        return date_str


def fetch_announcements(
    client: IDXClient,
    page_size: int = 20,
    index_from: int = 0,
    language: str = "id-id",
    kode_emiten: str = "",
    date_from: str = "19010101",
    date_to: str = "",
    keyword: str = ""
) -> List[Dict[str, Any]]:
    """Fetch company announcements from IDX."""
    filters = []
    if kode_emiten:
        filters.append(f"stock: {kode_emiten}")
    if keyword:
        filters.append(f"keyword: {keyword}")
    if date_from and date_from != "19010101":
        filters.append(f"from: {date_from}")
    if date_to:
        filters.append(f"to: {date_to}")
    
    filter_str = f" ({', '.join(filters)})" if filters else ""
    print(f"Fetching {page_size} announcements{filter_str} (language: {language})...")
    
    response = client.get_announcements(
        page_size=page_size,
        index_from=index_from,
        language=language,
        kode_emiten=kode_emiten,
        date_from=date_from,
        date_to=date_to,
        keyword=keyword
    )
    
    # The API returns data in 'Replies' key, not 'Results'
    replies = response.get('Replies', [])
    
    # Normalize and clean the data
    announcements = []
    for item in replies:
        pengumuman = item.get('pengumuman', {})
        announcement = {
            'kode_emiten': pengumuman.get('Kode_Emiten', '').strip(),
            'no_pengumuman': pengumuman.get('NoPengumuman', ''),
            'judul': clean_text(pengumuman.get('JudulPengumuman', '')),
            'tanggal': format_date(pengumuman.get('TglPengumuman', '')),
            'jenis': pengumuman.get('JenisPengumuman', ''),
            'perihal': clean_text(pengumuman.get('PerihalPengumuman', '')),
            'attachments': len(item.get('attachments', [])),
        }
        announcements.append(announcement)
    
    return announcements


def filter_announcements(
    announcements: List[Dict[str, Any]],
    keyword: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Filter announcements by keyword (client-side)."""
    if not keyword:
        return announcements
    
    keyword_lower = keyword.lower()
    return [
        a for a in announcements
        if keyword_lower in a['judul'].lower() 
        or keyword_lower in a['perihal'].lower()
        or keyword_lower in a['kode_emiten'].lower()
    ]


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


def write_markdown(data: List[Dict[str, Any]], filename: str):
    """Write data to Markdown file."""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("# IDX Company Announcements\n\n")
        f.write(f"*Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n\n")
        f.write(f"*Total announcements: {len(data)}*\n\n")
        f.write("---\n\n")
        
        for i, item in enumerate(data, 1):
            f.write(f"## {i}. {item['judul']}\n\n")
            f.write(f"- **Emiten:** {item['kode_emiten']}\n")
            f.write(f"- **Announcement No:** {item['no_pengumuman']}\n")
            f.write(f"- **Date:** {item['tanggal']}\n")
            f.write(f"- **Type:** {item['jenis']}\n")
            if item['perihal']:
                f.write(f"- **Subject:** {item['perihal']}\n")
            f.write(f"- **Attachments:** {item['attachments']}\n")
            f.write("\n---\n\n")
    
    print(f"Data saved to {filename}")


def display_announcements(announcements: List[Dict[str, Any]], limit: int = 20):
    """Display announcements in a formatted table."""
    print("\n" + "=" * 100)
    print(f"{'#':<4} {'Code':<8} {'Date':<20} {'Title':<60}")
    print("=" * 100)
    
    for i, a in enumerate(announcements[:limit], 1):
        title = a['judul'][:57] + "..." if len(a['judul']) > 60 else a['judul']
        print(f"{i:<4} {a['kode_emiten']:<8} {a['tanggal']:<20} {title:<60}")
    
    if len(announcements) > limit:
        print(f"\n... and {len(announcements) - limit} more")
    
    print("=" * 100)


def main():
    parser = argparse.ArgumentParser(
        description="Fetch and export company announcements from IDX",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Get latest announcements
  python fetch_announcements.py --limit 50
  
  # Get announcements for specific stock
  python fetch_announcements.py --emiten BBRI --date-from 20240101 --date-to 20241231
  
  # Search for dividend announcements (API-side)
  python fetch_announcements.py --keyword "dividend" --limit 20
  
  # Search for specific stock code in keyword (like INET example)
  python fetch_announcements.py --keyword "INET" --limit 10
  
  # Client-side filtering (search in title/subject)
  python fetch_announcements.py --search "dividen" --format markdown
  
  # Get English announcements
  python fetch_announcements.py --language en-us --format json --output news.json
        """
    )
    
    parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Number of announcements to fetch (default: 20)"
    )
    
    parser.add_argument(
        "--emiten",
        help="Filter by specific stock code (e.g., BBRI, TLKM)"
    )
    
    parser.add_argument(
        "--date-from",
        default="19010101",
        help="Start date in YYYYMMDD format (default: 19010101)"
    )
    
    parser.add_argument(
        "--date-to",
        help="End date in YYYYMMDD format (default: today)"
    )
    
    parser.add_argument(
        "--search",
        help="Filter announcements by keyword (client-side filtering in title/subject)"
    )
    
    parser.add_argument(
        "--keyword",
        help="Search keyword for API-side filtering (searches in announcement content)"
    )
    
    parser.add_argument(
        "--language",
        choices=["id-id", "en-us"],
        default="id-id",
        help="Language code (default: id-id)"
    )
    
    parser.add_argument(
        "--format",
        choices=["csv", "json", "markdown"],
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
        # Fetch announcements
        announcements = fetch_announcements(
            client,
            page_size=args.limit,
            language=args.language,
            kode_emiten=args.emiten or "",
            date_from=args.date_from,
            date_to=args.date_to or "",
            keyword=args.keyword or ""
        )
        
        # Apply client-side filtering if search term provided
        if args.search:
            announcements = filter_announcements(announcements, keyword=args.search)
            print(f"After filtering: {len(announcements)} announcements")
        
        # Display data
        if not args.no_display and args.output is None:
            display_announcements(announcements)
        
        # Save to file if output specified
        if args.output:
            if args.format == "csv":
                write_csv(announcements, args.output)
            elif args.format == "json":
                write_json(announcements, args.output)
            elif args.format == "markdown":
                write_markdown(announcements, args.output)
        elif args.no_display:
            print("No output specified. Use --output or remove --no-display")
    
    except Exception as e:
        print(f"Error fetching announcements: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
