#!/usr/bin/env python3
"""
Fetch and Export Company Profiles from IDX

This script fetches company profiles and detailed information from IDX and 
exports them to CSV or JSON format.

Usage:
    python fetch_company_profiles.py --all --output companies.csv
    python fetch_company_profiles.py --detail BBRI --output bbri.json
    python fetch_company_profiles.py --search "bank" --output banks.csv
    python fetch_company_profiles.py --sector "Keuangan" --format json

Options:
    --all: Fetch all company profiles
    --detail: Fetch detailed profile for specific stock code
    --search: Filter companies by keyword
    --sector: Filter companies by sector
    --board: Filter by board type (Utama, Pengembangan, etc.)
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


def flatten_company(company: Dict[str, Any]) -> Dict[str, Any]:
    """Flatten company profile for CSV export."""
    return {
        'kode_emiten': company.get('KodeEmiten', ''),
        'nama_emiten': company.get('NamaEmiten', ''),
        'sektor': company.get('Sektor', ''),
        'sub_sektor': company.get('SubSektor', ''),
        'industri': company.get('Industri', ''),
        'sub_industri': company.get('SubIndustri', ''),
        'papan_pencatatan': company.get('PapanPencatatan', ''),
        'tanggal_pencatatan': company.get('TanggalPencatatan', ''),
        'alamat': company.get('Alamat', '').replace('\n', ' '),
        'telepon': company.get('Telepon', ''),
        'email': company.get('Email', ''),
        'website': company.get('Website', ''),
        'npwp': company.get('NPWP', ''),
        'bae': company.get('BAE', ''),
        'kegiatan_usaha': company.get('KegiatanUsahaUtama', ''),
        'efek_saham': company.get('EfekEmiten_Saham', False),
        'efek_obligasi': company.get('EfekEmiten_Obligasi', False),
        'efek_etf': company.get('EfekEmiten_ETF', False),
    }


def fetch_all_companies(client: IDXClient) -> List[Dict[str, Any]]:
    """Fetch all company profiles."""
    print("Fetching all company profiles...")
    response = client.get_company_profiles(start=0, length=9999)
    return response.get('data', [])


def fetch_company_detail(client: IDXClient, kode_emiten: str) -> Dict[str, Any]:
    """Fetch detailed company profile."""
    print(f"Fetching detailed profile for {kode_emiten}...")
    return client.get_company_detail(kode_emiten)


def filter_companies(
    companies: List[Dict[str, Any]],
    keyword: Optional[str] = None,
    sector: Optional[str] = None,
    board: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Filter companies by criteria."""
    filtered = companies
    
    if keyword:
        keyword_lower = keyword.lower()
        filtered = [
            c for c in filtered
            if keyword_lower in c.get('NamaEmiten', '').lower()
            or keyword_lower in c.get('KodeEmiten', '').lower()
        ]
    
    if sector:
        sector_lower = sector.lower()
        filtered = [
            c for c in filtered
            if sector_lower in c.get('Sektor', '').lower()
        ]
    
    if board:
        board_lower = board.lower()
        filtered = [
            c for c in filtered
            if board_lower in c.get('PapanPencatatan', '').lower()
        ]
    
    return filtered


def display_companies(companies: List[Dict[str, Any]], limit: int = 20):
    """Display companies in a formatted table."""
    print("\n" + "=" * 100)
    print(f"{'#':<4} {'Code':<8} {'Name':<40} {'Sector':<25} {'Board':<15}")
    print("=" * 100)
    
    for i, c in enumerate(companies[:limit], 1):
        name = c.get('NamaEmiten', '')[:37] + "..." if len(c.get('NamaEmiten', '')) > 40 else c.get('NamaEmiten', '')
        sector = c.get('Sektor', '')[:22] + "..." if len(c.get('Sektor', '')) > 25 else c.get('Sektor', '')
        print(f"{i:<4} {c.get('KodeEmiten', ''):<8} {name:<40} {sector:<25} {c.get('PapanPencatatan', ''):<15}")
    
    if len(companies) > limit:
        print(f"\n... and {len(companies) - limit} more")
    
    print("=" * 100)


def display_company_detail(detail: Dict[str, Any]):
    """Display detailed company information."""
    profile = detail.get('Profiles', [{}])[0] if detail.get('Profiles') else {}
    
    print("\n" + "=" * 80)
    print("COMPANY DETAIL")
    print("=" * 80)
    
    print(f"\nName: {profile.get('NamaEmiten', 'N/A')}")
    print(f"Code: {profile.get('KodeEmiten', 'N/A')}")
    print(f"Sector: {profile.get('Sektor', 'N/A')} / {profile.get('SubSektor', 'N/A')}")
    print(f"Industry: {profile.get('Industri', 'N/A')}")
    print(f"Board: {profile.get('PapanPencatatan', 'N/A')}")
    print(f"Listing Date: {profile.get('TanggalPencatatan', 'N/A')}")
    
    if profile.get('Alamat'):
        print(f"\nAddress:\n{profile.get('Alamat')}")
    
    if profile.get('KegiatanUsahaUtama'):
        print(f"\nMain Business Activity:\n{profile.get('KegiatanUsahaUtama')}")
    
    # Board of Directors
    direktur = detail.get('Direktur', [])
    if direktur:
        print(f"\nBoard of Directors ({len(direktur)}):")
        for d in direktur:
            afiliasi = "(Affiliated)" if d.get('Afiliasi') else ""
            print(f"  - {d.get('Nama', 'N/A')} - {d.get('Jabatan', 'N/A')} {afiliasi}")
    
    # Commissioners
    komisaris = detail.get('Komisaris', [])
    if komisaris:
        print(f"\nCommissioners ({len(komisaris)}):")
        for k in komisaris:
            independen = "(Independent)" if k.get('Independen') else ""
            print(f"  - {k.get('Nama', 'N/A')} - {k.get('Jabatan', 'N/A')} {independen}")
    
    # Shareholders
    shareholders = detail.get('PemegangSaham', [])
    if shareholders:
        print(f"\nMajor Shareholders ({len(shareholders)}):")
        for s in shareholders[:10]:  # Show top 10
            pct = s.get('Persentase', 0)
            print(f"  - {s.get('Nama', 'N/A')}: {pct:.2f}%")
    
    # Corporate Secretary
    sekretaris = detail.get('Sekretaris', [])
    if sekretaris:
        s = sekretaris[0]
        print(f"\nCorporate Secretary:")
        print(f"  Name: {s.get('Nama', 'N/A')}")
        print(f"  Email: {s.get('Email', 'N/A')}")
        print(f"  Phone: {s.get('Telepon', 'N/A')}")
    
    print("\n" + "=" * 80)


def write_csv(companies: List[Dict[str, Any]], filename: str):
    """Write companies to CSV file."""
    if not companies:
        print("No data to write")
        return
    
    flat_companies = [flatten_company(c) for c in companies]
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=flat_companies[0].keys())
        writer.writeheader()
        writer.writerows(flat_companies)
    
    print(f"Data saved to {filename}")


def write_json(data: Any, filename: str):
    """Write data to JSON file."""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"Data saved to {filename}")


def main():
    parser = argparse.ArgumentParser(
        description="Fetch and export company profiles from IDX",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python fetch_company_profiles.py --all --output companies.csv
  python fetch_company_profiles.py --detail BBRI
  python fetch_company_profiles.py --search "bank" --format json
  python fetch_company_profiles.py --sector "Keuangan" --board "Utama"
        """
    )
    
    parser.add_argument(
        "--all",
        action="store_true",
        help="Fetch all company profiles"
    )
    
    parser.add_argument(
        "--detail",
        metavar="CODE",
        help="Fetch detailed profile for specific stock code (e.g., BBRI)"
    )
    
    parser.add_argument(
        "--search",
        help="Filter companies by keyword"
    )
    
    parser.add_argument(
        "--sector",
        help="Filter companies by sector (e.g., 'Keuangan', 'Energi')"
    )
    
    parser.add_argument(
        "--board",
        help="Filter by board type (Utama, Pengembangan, Pemantauan Khusus)"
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
    
    if not args.all and not args.detail:
        parser.error("Either --all or --detail must be specified")
    
    # Initialize client
    client = IDXClient()
    
    if args.detail:
        # Fetch single company detail
        try:
            detail = fetch_company_detail(client, args.detail.upper())
            
            if not args.no_display:
                display_company_detail(detail)
            
            if args.output:
                write_json(detail, args.output)
            elif args.no_display:
                print("No output specified")
                
        except Exception as e:
            print(f"Error fetching company detail: {e}")
            sys.exit(1)
    
    else:
        # Fetch all companies
        try:
            companies = fetch_all_companies(client)
            print(f"Fetched {len(companies)} companies")
            
            # Apply filters
            if args.search or args.sector or args.board:
                companies = filter_companies(
                    companies,
                    keyword=args.search,
                    sector=args.sector,
                    board=args.board
                )
                print(f"After filtering: {len(companies)} companies")
            
            # Display
            if not args.no_display:
                display_companies(companies)
            
            # Save
            if args.output:
                if args.format == "csv":
                    write_csv(companies, args.output)
                else:
                    write_json(companies, args.output)
            elif args.no_display:
                print("No output specified")
                
        except Exception as e:
            print(f"Error fetching companies: {e}")
            sys.exit(1)


if __name__ == "__main__":
    main()
