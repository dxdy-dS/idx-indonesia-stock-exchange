#!/usr/bin/env python3
"""
IDX (Indonesia Stock Exchange) API Client

A Python client for interacting with the IDX (Bursa Efek Indonesia) public API.
Provides access to stock market data, company announcements, trading summaries,
index charts, company profiles, financial data, broker data, and corporate actions.

Usage:
    from idx_client import IDXClient
    
    client = IDXClient()
    indices = client.get_index_list()
    print(indices)

Note: This client requires curl_cffi to bypass Cloudflare protection.
Install with: pip install curl-cffi
"""

import json
import time
from typing import Optional, Dict, List, Any, Union
from datetime import datetime
from dataclasses import dataclass

# Try to import curl_cffi for Cloudflare bypass, fallback to requests
try:
    from curl_cffi import requests as curl_requests
    from curl_cffi.requests.exceptions import HTTPError as CurlHTTPError
    CURL_CFFI_AVAILABLE = True
except ImportError:
    CURL_CFFI_AVAILABLE = False

# Always import standard requests for exception types and fallback
import requests
from requests.exceptions import HTTPError, RequestException


# Referer headers for specific endpoints
ENDPOINT_REFERERS = {
    "DigitalStatistic/GetApiDataPaginated": "https://www.idx.co.id/id/data-pasar/laporan-statistik/digital-statistic/monthly/financial-report-and-ratio-of-listed-companies/financial-data-and-ratio",
    "ListedCompany/GetCompanyProfiles": "https://www.idx.co.id/id/perusahaan-tercatat/profil-perusahaan/",
    "ListedCompany/GetCompanyProfilesDetail": "https://www.idx.co.id/id/perusahaan-tercatat/profil-perusahaan/",
    "ExchangeMember/GetBrokerSearch": "https://www.idx.co.id/id/members-and-participants/exchange-member-directory/",
    "ListedCompany/GetAnnouncement": "https://www.idx.co.id/id/perusahaan-tercatat/ringkasan-perusahaan/",
    "ListingActivity/GetIssuedHistory": "https://www.idx.co.id/id/perusahaan-tercatat/aktivitas-pencatatan/",
    "TradingSummary/GetIndexSummary": "https://www.idx.co.id/id/data-pasar/ringkasan-perdagangan/",
}


@dataclass
class StockData:
    """Represents stock market data."""
    code: str
    price: float
    change: float
    percent: float
    volume: float
    value: float
    frequency: float
    
    @property
    def is_gainer(self) -> bool:
        """Check if stock is gaining."""
        return self.change > 0
    
    @property
    def is_loser(self) -> bool:
        """Check if stock is losing."""
        return self.change < 0


@dataclass
class IndexData:
    """Represents market index data."""
    code: str
    closing: str
    change: str
    percent: str
    current: str
    time: str


class IDXClient:
    """
    Client for IDX (Indonesia Stock Exchange) API.
    
    Provides methods to fetch market data, stock information, 
    company announcements, trading statistics, company profiles,
    financial data, and broker information.
    
    This client uses curl_cffi with browser impersonation to bypass
    Cloudflare protection. Make sure to install curl_cffi:
        pip install curl-cffi
    
    Args:
        base_url: Base URL for IDX API (default: https://www.idx.co.id/primary)
        timeout: Request timeout in seconds (default: 30)
        delay: Delay between requests in seconds (default: 1)
        max_retries: Maximum number of retries for failed requests (default: 3)
    """
    
    BASE_URL = "https://www.idx.co.id/primary"
    
    # Valid periods for chart data
    CHART_PERIODS = ["1D", "1W", "1M", "3M", "6M", "1Y", "5Y"]
    
    # Valid index codes
    INDEX_CODES = [
        "COMPOSITE", "LQ45", "JII70", "KOMPAS100", 
        "SRIKEHATI", "IDX30", "IDXBUMN20"
    ]
    
    def __init__(
        self, 
        base_url: Optional[str] = None, 
        timeout: int = 30,
        delay: float = 1.0,
        max_retries: int = 3
    ):
        self.base_url = base_url or self.BASE_URL
        self.timeout = timeout
        self.delay = delay
        self.max_retries = max_retries
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9,id;q=0.8',
            'Referer': 'https://www.idx.co.id/'
        })
    
    def _get_referer(self, endpoint: str) -> str:
        """Get the appropriate referer for an endpoint."""
        for key, referer in ENDPOINT_REFERERS.items():
            if key in endpoint:
                return referer
        return 'https://www.idx.co.id/'
    
    def _make_request(
        self, 
        endpoint: str, 
        params: Optional[Dict] = None,
        retry_count: int = 0
    ) -> Any:
        """
        Make a GET request to the API with retry logic.
        
        Uses curl_cffi with browser impersonation if available to bypass Cloudflare.
        Falls back to standard requests if curl_cffi is not installed.
        
        Args:
            endpoint: API endpoint path
            params: Query parameters
            retry_count: Current retry attempt
            
        Returns:
            JSON response data
            
        Raises:
            RequestException: If request fails after all retries
        """
        url = f"{self.base_url}/{endpoint}"
        referer = self._get_referer(endpoint)
        
        try:
            if CURL_CFFI_AVAILABLE:
                # Use curl_cffi with chrome impersonation to bypass Cloudflare
                response = curl_requests.get(
                    url, 
                    params=params, 
                    timeout=self.timeout,
                    impersonate="chrome",
                    headers={
                        'Accept': 'application/json, text/plain, */*',
                        'Accept-Language': 'en-US,en;q=0.9,id;q=0.8',
                        'Referer': referer
                    }
                )
            else:
                # Fallback to standard requests
                response = self.session.get(
                    url, 
                    params=params, 
                    timeout=self.timeout
                )
            
            response.raise_for_status()
            
            # Add delay after successful request to avoid rate limiting
            if self.delay > 0:
                time.sleep(self.delay)
            
            return response.json()
            
        except (HTTPError, CurlHTTPError) as e:
            # Check if we should retry
            if retry_count < self.max_retries:
                wait_time = (2 ** retry_count) * 2  # Exponential backoff: 2, 4, 8 seconds
                print(f"  Request failed (attempt {retry_count + 1}/{self.max_retries + 1}). "
                      f"Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
                return self._make_request(endpoint, params, retry_count + 1)
            raise RequestException(f"HTTP Error after {self.max_retries + 1} attempts: {e}")
            
        except json.JSONDecodeError as e:
            raise RequestException(f"JSON Decode Error: {e}")
    
    # ==================== Market Index Methods ====================
    
    def get_index_list(self) -> List[IndexData]:
        """
        Get list of market indices with current values.
        
        Returns:
            List of IndexData objects containing index information
        """
        data = self._make_request("home/GetIndexList")
        
        return [
            IndexData(
                code=item.get("IndexCode", ""),
                closing=item.get("Closing", ""),
                change=item.get("Change", ""),
                percent=item.get("Percent", ""),
                current=item.get("Current", ""),
                time=item.get("Time", "")
            )
            for item in data
        ]
    
    def get_index_summary(self, length: int = 9999, start: int = 0) -> Dict[str, Any]:
        """
        Get detailed index summaries with trading statistics.
        
        Args:
            length: Number of results to return
            start: Starting index for pagination
            
        Returns:
            Dictionary containing index summaries
        """
        params = {"length": length, "start": start}
        return self._make_request("TradingSummary/GetIndexSummary", params)
    
    def get_index_chart(
        self, 
        index_code: str = "COMPOSITE", 
        period: str = "1D"
    ) -> Dict[str, Any]:
        """
        Get historical chart data for a specific index.
        
        Args:
            index_code: Index code (e.g., "COMPOSITE", "LQ45")
            period: Time period ("1D", "1W", "1M", "3M", "6M", "1Y", "5Y")
            
        Returns:
            Dictionary containing chart data points
        """
        if index_code not in self.INDEX_CODES:
            raise ValueError(
                f"Invalid index_code. Must be one of: {self.INDEX_CODES}"
            )
        
        if period not in self.CHART_PERIODS:
            raise ValueError(
                f"Invalid period. Must be one of: {self.CHART_PERIODS}"
            )
        
        params = {
            "indexCode": index_code,
            "period": period
        }
        
        return self._make_request("helper/GetIndexChart", params)
    
    # ==================== Trading Summary Methods ====================
    
    def get_trade_summary(self, lang: str = "id") -> List[Dict[str, Any]]:
        """
        Get trading summary by security type.
        
        Args:
            lang: Language code ("id" or "en")
            
        Returns:
            List of trading summary data by security type
        """
        params = {"lang": lang}
        return self._make_request("Home/GetTradeSummary", params)
    
    def get_bond_summary(self) -> List[Dict[str, Any]]:
        """
        Get bond trading summary.
        
        Returns:
            List of bond summary data (GOV, CORP, ABS)
        """
        return self._make_request("Home/GetBondSummary")
    
    def get_derivative_summary(self) -> List[Dict[str, Any]]:
        """
        Get derivatives trading summary.
        
        Returns:
            List of derivatives summary data (FUTURES)
        """
        return self._make_request("Home/GetDerivativeSummary")
    
    # ==================== Top Movers Methods ====================
    
    def get_top_value(self, limit: int = 7) -> List[StockData]:
        """
        Get top stocks by trading value.
        
        Args:
            limit: Number of results to return
            
        Returns:
            List of StockData objects sorted by trading value
        """
        params = {"resultCount": limit}
        data = self._make_request("Home/GetTopValue", params)
        
        return [
            StockData(
                code=item.get("Code", ""),
                price=float(item.get("Price", 0)),
                change=float(item.get("Change", 0)),
                percent=float(item.get("Percent", 0)),
                volume=float(item.get("Volume", 0)),
                value=float(item.get("Value", 0)),
                frequency=float(item.get("Frequency", 0))
            )
            for item in data
        ]
    
    def get_top_volume(self, limit: int = 7) -> List[StockData]:
        """
        Get top stocks by trading volume.
        
        Args:
            limit: Number of results to return
            
        Returns:
            List of StockData objects sorted by trading volume
        """
        params = {"resultCount": limit}
        data = self._make_request("Home/GetTopVolume", params)
        
        return [
            StockData(
                code=item.get("Code", ""),
                price=float(item.get("Price", 0)),
                change=float(item.get("Change", 0)),
                percent=float(item.get("Percent", 0)),
                volume=float(item.get("Volume", 0)),
                value=float(item.get("Value", 0)),
                frequency=float(item.get("Frequency", 0))
            )
            for item in data
        ]
    
    def get_top_gainers(self, limit: int = 7) -> List[StockData]:
        """
        Get top gaining stocks.
        
        Args:
            limit: Number of results to return
            
        Returns:
            List of StockData objects sorted by percentage gain
        """
        params = {"resultCount": limit}
        data = self._make_request("Home/GetTopGainer", params)
        
        return [
            StockData(
                code=item.get("Code", ""),
                price=float(item.get("Price", 0)),
                change=float(item.get("Change", 0)),
                percent=float(item.get("Percent", 0)),
                volume=float(item.get("Volume", 0)),
                value=float(item.get("Value", 0)),
                frequency=float(item.get("Frequency", 0))
            )
            for item in data
        ]
    
    def get_top_frequency(self, limit: int = 7) -> List[StockData]:
        """
        Get most frequently traded stocks.
        
        Args:
            limit: Number of results to return
            
        Returns:
            List of StockData objects sorted by trading frequency
        """
        params = {"resultCount": limit}
        data = self._make_request("Home/GetTopFrequent", params)
        
        return [
            StockData(
                code=item.get("Code", ""),
                price=float(item.get("Price", 0)),
                change=float(item.get("Change", 0)),
                percent=float(item.get("Percent", 0)),
                volume=float(item.get("Volume", 0)),
                value=float(item.get("Value", 0)),
                frequency=float(item.get("Frequency", 0))
            )
            for item in data
        ]
    
    # ==================== Company Profile Methods ====================
    
    def get_company_profiles(
        self, 
        start: int = 0, 
        length: int = 9999
    ) -> Dict[str, Any]:
        """
        Get all listed companies with basic information.
        
        Args:
            start: Starting index for pagination
            length: Number of results to return
            
        Returns:
            Dictionary containing company profiles with keys:
            - draw: DataTables draw counter
            - recordsTotal: Total number of records
            - recordsFiltered: Number of filtered records
            - data: List of company profile objects
        """
        params = {"start": start, "length": length}
        return self._make_request("ListedCompany/GetCompanyProfiles", params)
    
    def get_company_detail(
        self, 
        kode_emiten: str, 
        language: str = "id-id"
    ) -> Dict[str, Any]:
        """
        Get detailed company profile including board members and shareholders.
        
        Args:
            kode_emiten: Stock code (e.g., "BBRI", "TLKM")
            language: Language code ("id-id" or "en-us")
            
        Returns:
            Dictionary containing detailed company information with keys:
            - Profiles: List of company profile objects
            - Sekretaris: List of corporate secretary info
            - Direktur: List of board of directors
            - Komisaris: List of commissioners
            - KomiteAudit: List of audit committee members
            - PemegangSaham: List of shareholders
        """
        params = {
            "KodeEmiten": kode_emiten,
            "language": language
        }
        return self._make_request("ListedCompany/GetCompanyProfilesDetail", params)
    
    def get_announcements(
        self, 
        page_size: int = 10, 
        index_from: int = 0,
        language: str = "id-id",
        kode_emiten: str = "",
        emiten_type: str = "*",
        date_from: str = "19010101",
        date_to: str = "",
        keyword: str = ""
    ) -> Dict[str, Any]:
        """
        Get company announcements and disclosures.
        
        Args:
            page_size: Number of results per page
            index_from: Starting index for pagination
            language: Language code ("id-id" or "en-us")
            kode_emiten: Stock code filter (e.g., "BBRI", "TLKM")
            emiten_type: Emiten type filter (default "*" for all)
            date_from: Start date in YYYYMMDD format (default "19010101")
            date_to: End date in YYYYMMDD format (default today)
            keyword: Search keyword for filtering announcements
            
        Returns:
            Dictionary containing announcements and metadata
            
        Examples:
            # Get all BBRI announcements in 2024
            client.get_announcements(
                kode_emiten="BBRI",
                date_from="20240101",
                date_to="20241231"
            )
            
            # Search for dividend announcements
            client.get_announcements(keyword="dividend", page_size=50)
        """
        # Set default date_to to today if not provided
        if not date_to:
            date_to = datetime.now().strftime("%Y%m%d")
        
        params = {
            "pageSize": page_size,
            "indexFrom": index_from,
            "language": language,
            "kodeEmiten": kode_emiten,
            "emitenType": emiten_type,
            "dateFrom": date_from,
            "dateTo": date_to,
        }
        
        # Add keyword if provided
        if keyword:
            params["keyword"] = keyword
        
        return self._make_request("ListedCompany/GetAnnouncement", params)
    
    # ==================== Corporate Actions Methods ====================
    
    def get_issued_history(
        self,
        date_from: str,
        date_to: str,
        ca_type: str = "",
        start: int = 0,
        length: int = 9999
    ) -> Dict[str, Any]:
        """
        Get corporate action history (splits, dividends, rights issues).
        
        Args:
            date_from: Start date in YYYYMMDD format
            date_to: End date in YYYYMMDD format
            ca_type: Corporate action type filter (optional)
            start: Starting index for pagination
            length: Number of results to return
            
        Returns:
            Dictionary containing corporate action history
        """
        params = {
            "caType": ca_type,
            "dateFrom": date_from,
            "dateTo": date_to,
            "start": start,
            "length": length
        }
        return self._make_request("ListingActivity/GetIssuedHistory", params)
    
    def get_relisting_data(
        self,
        page_size: int = 10,
        index_from: int = 0
    ) -> Dict[str, Any]:
        """
        Get relisting activities data.
        
        Args:
            page_size: Number of results per page
            index_from: Starting index for pagination
            
        Returns:
            Dictionary containing relisting activities
        """
        params = {
            "pageSize": page_size,
            "indexFrom": index_from
        }
        
        return self._make_request("Home/GetRelistingData", params)
    
    def get_uma_data(self, limit: int = 10) -> Dict[str, Any]:
        """
        Get Unusual Market Activity (UMA) notifications.
        
        Args:
            limit: Number of results to return
            
        Returns:
            Dictionary containing UMA notifications
        """
        params = {"resultCount": limit}
        return self._make_request("Home/GetUmaData", params)
    
    def get_suspend_data(self, limit: int = 10) -> Dict[str, Any]:
        """
        Get trading suspension data.
        
        Args:
            limit: Number of results to return
            
        Returns:
            Dictionary containing suspension data
        """
        params = {"resultCount": limit}
        return self._make_request("Home/GetSuspendData", params)
    
    # ==================== News & Calendar Methods ====================
    
    def get_news(
        self, 
        page_number: int = 1, 
        page_size: int = 10,
        is_headline: bool = False,
        locale: str = "id-id"
    ) -> Dict[str, Any]:
        """
        Get news articles from IDX.
        
        Args:
            page_number: Page number (1-based)
            page_size: Number of results per page
            is_headline: Filter for headline news only
            locale: Locale code ("id-id" or "en-us")
            
        Returns:
            Dictionary containing news articles and metadata
        """
        params = {
            "pageNumber": page_number,
            "pageSize": page_size,
            "isHeadline": 1 if is_headline else 0,
            "locale": locale
        }
        
        return self._make_request("NewsAnnouncement/GetNewsSearch", params)
    
    def get_etd_td_announcements(
        self,
        announcement_type: str = "etd",
        page_size: int = 10,
        index_from: int = 1
    ) -> Dict[str, Any]:
        """
        Get ETD (Efek Tidak Dijamin) or TD (Transaksi Dipisahkan) announcements.
        
        Args:
            announcement_type: Type of announcement ("etd" or "td")
            page_size: Number of results per page
            index_from: Starting index for pagination (1-based)
            
        Returns:
            Dictionary containing ETD/TD announcements
        """
        params = {
            "type": announcement_type,
            "pageSize": page_size,
            "indexFrom": index_from
        }
        
        return self._make_request("NewsAnnouncement/GetEtdTd", params)
    
    def get_market_calendar(
        self,
        range_type: str = "m",
        date: Optional[str] = None,
        start: int = 0,
        length: int = 9999,
        code: str = "",
        language: str = "id-id",
        search: str = ""
    ) -> Dict[str, Any]:
        """
        Get market calendar and corporate actions.
        
        Args:
            range_type: Calendar range ("d"=day, "w"=week, "m"=month)
            date: Reference date in YYYYMMDD format (default: today)
            start: Starting index for pagination
            length: Number of results to return
            code: Stock code filter (e.g., "BBRI", "TLKM", "INET")
            language: Language code ("id-id" or "en-us")
            search: Search keyword for filtering events
            
        Returns:
            Dictionary containing calendar events and corporate actions
            
        Examples:
            # Get calendar for specific date
            client.get_market_calendar(range_type="d", date="20260205")
            
            # Get calendar for specific stock
            client.get_market_calendar(code="INET", range_type="d", date="20260205")
            
            # Get weekly calendar with pagination
            client.get_market_calendar(range_type="w", start=0, length=100)
        """
        if date is None:
            date = datetime.now().strftime("%Y%m%d")
        
        params = {
            "range": range_type,
            "date": date,
            "start": start,
            "length": length,
            "code": code,
            "language": language,
            "search": search
        }
        
        return self._make_request("Home/GetCalendar", params)
    
    def get_home_content(self, lang: str = "id") -> Dict[str, Any]:
        """
        Get home page content including banners and featured news.
        
        Args:
            lang: Language code ("id" or "en")
            
        Returns:
            Dictionary containing home page content
        """
        params = {"lang": lang}
        return self._make_request("home/content", params)
    
    # ==================== Financial Data Methods ====================
    
    def get_financial_data(
        self,
        period_year: int = 2024,
        period_quarter: int = 4,
        data_type: str = "yearly",
        cumulative: bool = False,
        page_size: int = 100,
        page_number: int = 1,
        search: str = ""
    ) -> Dict[str, Any]:
        """
        Get financial ratios and financial data of listed companies.
        
        Note: This endpoint has stricter rate limiting. Use delay parameter
        in client initialization to avoid 403 errors.
        
        Args:
            period_year: Year (e.g., 2024)
            period_quarter: Quarter (1-4)
            data_type: Period type ("yearly" or "quarterly")
            cumulative: Whether to get cumulative data
            page_size: Number of results per page
            page_number: Page number (1-based)
            search: Search keyword
            
        Returns:
            Dictionary containing financial data
        """
        params = {
            "urlName": "LINK_FINANCIAL_DATA_RATIO",
            "periodQuarter": period_quarter,
            "periodYear": period_year,
            "type": data_type,
            "isPrint": "false",
            "cumulative": "true" if cumulative else "false",
            "pageSize": page_size,
            "pageNumber": page_number,
            "search": search,
            "orderBy": ""
        }
        return self._make_request("DigitalStatistic/GetApiDataPaginated", params)
    
    def get_brokers(
        self,
        option: int = 0,
        license_type: str = "",
        start: int = 0,
        length: int = 9999
    ) -> Dict[str, Any]:
        """
        Get exchange member/broker directory.
        
        Args:
            option: Search option (0 = all)
            license_type: License type filter (optional)
            start: Starting index for pagination
            length: Number of results to return
            
        Returns:
            Dictionary containing broker information
        """
        params = {
            "option": option,
            "license": license_type,
            "start": start,
            "length": length
        }
        return self._make_request("ExchangeMember/GetBrokerSearch", params)


def main():
    """Demo usage of IDXClient."""
    client = IDXClient()
    
    print("=" * 60)
    print("IDX INDONESIA STOCK EXCHANGE API DEMO")
    print("=" * 60)
    
    # Get market indices
    print("\n1. Market Indices:")
    print("-" * 40)
    try:
        indices = client.get_index_list()
        for idx in indices[:3]:
            print(f"  {idx.code}: {idx.current} ({idx.percent})")
    except Exception as e:
        print(f"  Error: {e}")
    
    # Get top gainers
    print("\n2. Top 5 Gainers:")
    print("-" * 40)
    try:
        gainers = client.get_top_gainers(limit=5)
        for stock in gainers:
            print(f"  {stock.code}: +{stock.percent:.2f}% (Rp {stock.price:,.0f})")
    except Exception as e:
        print(f"  Error: {e}")
    
    # Get company count
    print("\n3. Listed Companies:")
    print("-" * 40)
    try:
        companies = client.get_company_profiles(start=0, length=1)
        total = companies.get('recordsTotal', 0)
        print(f"  Total listed companies: {total}")
    except Exception as e:
        print(f"  Error: {e}")
    
    # Get broker count
    print("\n4. Exchange Members (Brokers):")
    print("-" * 40)
    try:
        brokers = client.get_brokers(start=0, length=1)
        total = brokers.get('recordsTotal', 0)
        print(f"  Total brokers: {total}")
    except Exception as e:
        print(f"  Error: {e}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
