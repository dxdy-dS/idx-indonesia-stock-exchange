#!/usr/bin/env python3
"""
Fetch and Export Financial Data from IDX

This script fetches financial ratios and financial data of listed companies
from IDX and exports them to CSV or JSON format.

Usage:
    python fetch_financial_data.py --year 2024 --quarter 4 --type yearly
    python fetch_financial_data.py --emiten BBRI --year 2024
    python fetch_financial_data.py --year 2024 --format csv --output financials.csv
    python fetch_financial_data.py --top-roe 20 --year 2024

Options:
    --year: Fiscal year (default: 2024)
    --quarter: Quarter (1-4, default: 4)
    --type: Period type (yearly or quarterly, default: yearly)
    --emiten: Filter by specific stock code
    --top-roe: Show top N companies by ROE
    --top-per: Show top N companies by lowest PER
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


# Field mapping from API response to display names
# API uses lowercase/snake_case, we map to readable names
FIELD_MAP = {
    'code': 'KodeEmiten',
    'stockName': 'NamaEmiten',
    'sector': 'Sektor',
    'subSector': 'SubSektor',
    'industry': 'Industri',
    'subIndustry': 'SubIndustri',
    'assets': 'Assets',
    'liabilities': 'Liabilities',
    'equity': 'Equity',
    'sales': 'Revenue',  # Sales = Revenue
    'ebt': 'EBT',  # Earnings Before Tax
    'profitPeriod': 'ProfitPeriod',
    'profitAttrOwner': 'NetIncome',  # Profit Attributable to Owner = Net Income
    'eps': 'EPS',
    'bookValue': 'BookValue',
    'per': 'PER',
    'priceBV': 'PBV',  # Price to Book Value
    'deRatio': 'DER',  # Debt to Equity Ratio
    'roa': 'ROA',
    'roe': 'ROE',
    'npm': 'NPM',  # Net Profit Margin
    'fsDate': 'FinancialStatementDate',
    'fiscalYearEnd': 'FiscalYearEnd',
    'sharia': 'Sharia',
    'audit': 'Audit',
    'opini': 'Opini',
}


def normalize_financial_data(raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Normalize API response data to consistent format."""
    normalized = []
    for item in raw_data:
        normalized_item = {}
        for api_field, display_field in FIELD_MAP.items():
            value = item.get(api_field)
            # Convert percentage values (API returns as 47.318 for 47.318%)
            if api_field in ['roa', 'roe', 'npm'] and value is not None:
                value = value / 100  # Convert to decimal
            normalized_item[display_field] = value
        normalized.append(normalized_item)
    return normalized


def fetch_financial_data(
    client: IDXClient,
    year: int,
    quarter: int,
    data_type: str,
    page_size: int = 100
) -> List[Dict[str, Any]]:
    """Fetch all financial data with pagination."""
    all_data = []
    page = 1
    
    # Use longer delay for DigitalStatistic endpoint to avoid 403 errors
    # The original client might have a short delay, we need to be more careful
    original_delay = client.delay
    client.delay = 2.0  # 2 seconds between requests for financial data
    
    print(f"Fetching {data_type} financial data for Q{quarter} {year}...")
    print(f"Using {client.delay}s delay between requests to avoid rate limiting...")
    
    try:
        while True:
            print(f"  Fetching page {page}...")
            try:
                response = client.get_financial_data(
                    period_year=year,
                    period_quarter=quarter,
                    data_type=data_type,
                    page_size=page_size,
                    page_number=page
                )
            except Exception as e:
                print(f"  Error on page {page}: {e}")
                print(f"  Stopping at page {page - 1}. Fetched {len(all_data)} records so far.")
                break
            
            data = response.get('data', [])
            if not data:
                break
            
            # Normalize the data
            normalized = normalize_financial_data(data)
            all_data.extend(normalized)
            
            # Check if we've fetched all data
            if len(data) < page_size:
                break
            
            page += 1
    finally:
        # Restore original delay
        client.delay = original_delay
    
    print(f"Total records fetched: {len(all_data)}")
    return all_data


def filter_by_emiten(data: List[Dict[str, Any]], emiten_code: str) -> List[Dict[str, Any]]:
    """Filter financial data by stock code."""
    code_upper = emiten_code.upper()
    return [d for d in data if d.get('KodeEmiten', '').upper() == code_upper]


def get_top_by_roe(data: List[Dict[str, Any]], n: int) -> List[Dict[str, Any]]:
    """Get top N companies by ROE."""
    # Filter out companies with no ROE data
    valid_data = [d for d in data if d.get('ROE') is not None and d.get('ROE') > 0]
    # Sort by ROE descending
    sorted_data = sorted(valid_data, key=lambda x: x.get('ROE', 0), reverse=True)
    return sorted_data[:n]


def get_top_by_per(data: List[Dict[str, Any]], n: int) -> List[Dict[str, Any]]:
    """Get top N companies by lowest PER (most undervalued)."""
    # Filter out companies with no PER or negative PER
    valid_data = [d for d in data if d.get('PER') is not None and d.get('PER', 0) > 0]
    # Sort by PER ascending (lower is better)
    sorted_data = sorted(valid_data, key=lambda x: x.get('PER', float('inf')))
    return sorted_data[:n]


def get_top_by_eps(data: List[Dict[str, Any]], n: int) -> List[Dict[str, Any]]:
    """Get top N companies by EPS."""
    valid_data = [d for d in data if d.get('EPS') is not None and d.get('EPS') > 0]
    sorted_data = sorted(valid_data, key=lambda x: x.get('EPS', 0), reverse=True)
    return sorted_data[:n]


def format_currency(value: float) -> str:
    """Format large currency values (in millions IDR from API)."""
    if value is None:
        return "N/A"
    
    # API values are in millions (based on the sample data showing 89069.22 for assets)
    actual_value = value * 1_000_000
    
    if actual_value >= 1e12:
        return f"Rp {actual_value/1e12:.2f}T"
    elif actual_value >= 1e9:
        return f"Rp {actual_value/1e9:.2f}B"
    elif actual_value >= 1e6:
        return f"Rp {actual_value/1e6:.2f}M"
    else:
        return f"Rp {actual_value:,.0f}"


def display_financials(data: List[Dict[str, Any]], title: str = "Financial Data", limit: int = 20):
    """Display financial data in a formatted table."""
    print(f"\n{title}")
    print("=" * 120)
    print(f"{'#':<4} {'Code':<8} {'Name':<35} {'Assets':>12} {'Revenue':>12} {'Net Income':>12} {'ROE':>8} {'PER':>8}")
    print("-" * 120)
    
    for i, d in enumerate(data[:limit], 1):
        name = d.get('NamaEmiten', '')[:32] + "..." if len(str(d.get('NamaEmiten', ''))) > 35 else d.get('NamaEmiten', '')
        assets = format_currency(d.get('Assets'))
        revenue = format_currency(d.get('Revenue'))
        net_income = format_currency(d.get('NetIncome'))
        
        roe_val = d.get('ROE')
        roe = f"{roe_val*100:.2f}%" if roe_val is not None else "N/A"
        
        per_val = d.get('PER')
        per = f"{per_val:.2f}" if per_val is not None else "N/A"
        
        print(f"{i:<4} {d.get('KodeEmiten', ''):<8} {name:<35} {assets:>12} {revenue:>12} {net_income:>12} {roe:>8} {per:>8}")
    
    if len(data) > limit:
        print(f"\n... and {len(data) - limit} more")
    
    print("=" * 120)


def display_single_financial(data: Dict[str, Any]):
    """Display detailed financial data for a single company."""
    print("\n" + "=" * 70)
    print("FINANCIAL DATA")
    print("=" * 70)
    
    print(f"\nCompany: {data.get('NamaEmiten', 'N/A')}")
    print(f"Code: {data.get('KodeEmiten', 'N/A')}")
    print(f"Sector: {data.get('Sektor', 'N/A')} / {data.get('SubSektor', 'N/A')}")
    print(f"Industry: {data.get('Industri', 'N/A')}")
    print(f"Sharia: {data.get('Sharia', 'N/A')}")
    print(f"Fiscal Year End: {data.get('FiscalYearEnd', 'N/A')}")
    print(f"Financial Statement Date: {data.get('FinancialStatementDate', 'N/A')}")
    
    print("\n--- Balance Sheet ---")
    print(f"Assets:      {format_currency(data.get('Assets'))}")
    print(f"Liabilities: {format_currency(data.get('Liabilities'))}")
    print(f"Equity:      {format_currency(data.get('Equity'))}")
    
    print("\n--- Income Statement ---")
    print(f"Revenue:    {format_currency(data.get('Revenue'))}")
    print(f"EBT:        {format_currency(data.get('EBT'))}")
    print(f"Net Income: {format_currency(data.get('NetIncome'))}")
    print(f"EPS:        Rp {data.get('EPS', 0):,.2f}" if data.get('EPS') else "EPS:        N/A")
    
    print("\n--- Financial Ratios ---")
    roe = data.get('ROE')
    roa = data.get('ROA')
    per = data.get('PER')
    pbv = data.get('PBV')
    der = data.get('DER')
    npm = data.get('NPM')
    
    print(f"ROE:  {roe*100:.2f}%" if roe is not None else "ROE:  N/A")
    print(f"ROA:  {roa*100:.2f}%" if roa is not None else "ROA:  N/A")
    print(f"NPM:  {npm*100:.2f}%" if npm is not None else "NPM:  N/A")
    print(f"PER:  {per:.2f}" if per is not None else "PER:  N/A")
    print(f"PBV:  {pbv:.2f}" if pbv is not None else "PBV:  N/A")
    print(f"DER:  {der:.2f}" if der is not None else "DER:  N/A")
    print(f"Book Value: Rp {data.get('BookValue', 0):,.2f}" if data.get('BookValue') else "Book Value: N/A")
    
    if data.get('Audit') or data.get('Opini'):
        print(f"\nAudit: {data.get('Audit', 'N/A')}")
        print(f"Opini: {data.get('Opini', 'N/A')}")
    
    print("\n" + "=" * 70)


def write_csv(data: List[Dict[str, Any]], filename: str):
    """Write financial data to CSV file."""
    if not data:
        print("No data to write")
        return
    
    # Get all unique keys from the first item
    fieldnames = list(data[0].keys())
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    
    print(f"Data saved to {filename}")


def write_json(data: List[Dict[str, Any]], filename: str):
    """Write financial data to JSON file."""
    output = {
        "totalRecords": len(data),
        "data": data
    }
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"Data saved to {filename}")


def main():
    parser = argparse.ArgumentParser(
        description="Fetch and export financial data from IDX",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python fetch_financial_data.py --year 2024 --quarter 4 --type yearly
  python fetch_financial_data.py --emiten BBRI --year 2024
  python fetch_financial_data.py --top-roe 20 --year 2024
  python fetch_financial_data.py --top-per 20 --year 2024 --output undervalued.json
  python fetch_financial_data.py --year 2023 --quarter 3 --type quarterly
        """
    )
    
    parser.add_argument(
        "--year",
        type=int,
        default=2024,
        help="Fiscal year (default: 2024)"
    )
    
    parser.add_argument(
        "--quarter",
        type=int,
        default=4,
        choices=[1, 2, 3, 4],
        help="Quarter (1-4, default: 4)"
    )
    
    parser.add_argument(
        "--type",
        choices=["yearly", "quarterly"],
        default="yearly",
        help="Period type (default: yearly)"
    )
    
    parser.add_argument(
        "--emiten",
        help="Filter by specific stock code (e.g., BBRI)"
    )
    
    parser.add_argument(
        "--top-roe",
        type=int,
        metavar="N",
        help="Show top N companies by ROE"
    )
    
    parser.add_argument(
        "--top-per",
        type=int,
        metavar="N",
        help="Show top N companies by lowest PER"
    )
    
    parser.add_argument(
        "--top-eps",
        type=int,
        metavar="N",
        help="Show top N companies by EPS"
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
        # Fetch all financial data
        data = fetch_financial_data(
            client,
            year=args.year,
            quarter=args.quarter,
            data_type=args.type
        )
        
        if not data:
            print("No financial data available")
            sys.exit(1)
        
        # Filter by emiten if specified
        if args.emiten:
            data = filter_by_emiten(data, args.emiten)
            if not data:
                print(f"No data found for {args.emiten}")
                sys.exit(1)
            
            if not args.no_display:
                display_single_financial(data[0])
        
        # Get top by ROE
        elif args.top_roe:
            data = get_top_by_roe(data, args.top_roe)
            if not args.no_display:
                display_financials(data, f"Top {args.top_roe} Companies by ROE")
        
        # Get top by PER
        elif args.top_per:
            data = get_top_by_per(data, args.top_per)
            if not args.no_display:
                display_financials(data, f"Top {args.top_per} Companies by Lowest PER")
        
        # Get top by EPS
        elif args.top_eps:
            data = get_top_by_eps(data, args.top_eps)
            if not args.no_display:
                display_financials(data, f"Top {args.top_eps} Companies by EPS")
        
        else:
            if not args.no_display:
                display_financials(data)
        
        # Save to file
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
