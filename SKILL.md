---
name: idx-indonesia-stock-exchange
version: 1.1.0
description: >
  Comprehensive Python SDK and tools for interacting with IDX (Indonesia Stock Exchange/Bursa Efek Indonesia) API. 
  Provides access to stock market data, company announcements, trading summaries, index charts, top movers, 
  news, market calendar, company profiles, financial ratios, broker data, and corporate actions.
  Supports fetching real-time and historical data for Indonesian securities including stocks, bonds, ETFs, 
  derivatives, and mutual funds.
author: AI Assistant
tags:
  - finance
  - stock-market
  - indonesia
  - idx
  - api
  - trading
  - securities
  - bursa-efek-indonesia
  - bei
  - financial-data
  - broker
  - company-profiles
requires:
  - python>=3.8
  - requests
  - curl-cffi>=0.6.0  # Required for Cloudflare bypass
  - pandas
---

# IDX Indonesia Stock Exchange API Skill

This skill provides comprehensive access to the Indonesia Stock Exchange (IDX/Bursa Efek Indonesia) public API endpoints for retrieving market data, company information, announcements, trading statistics, financial ratios, and corporate actions.

## Base URL

```
https://www.idx.co.id/primary
```

## API Categories

### 1. Market Index Data

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/home/GetIndexList` | GET | Get all market indices (COMPOSITE, LQ45, etc.) with current values |
| `/helper/GetIndexChart` | GET | Get historical chart data for specific index |
| `/TradingSummary/GetIndexSummary` | GET | Get detailed index summaries with trading stats |

### 2. Trading Summary Data

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/Home/GetTradeSummary` | GET | Trading summary by security type (Stock, Bond, ETF, DIRE, etc.) |
| `/Home/GetBondSummary` | GET | Bond trading summary (GOV, CORP, ABS) |
| `/Home/GetDerivativeSummary` | GET | Derivatives trading summary (FUTURES) |

### 3. Top Movers Data

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/Home/GetTopValue` | GET | Top stocks by trading value |
| `/Home/GetTopVolume` | GET | Top stocks by trading volume |
| `/Home/GetTopGainer` | GET | Top gaining stocks by percentage |
| `/Home/GetTopFrequent` | GET | Most frequently traded stocks |

### 4. Company Profiles & Data

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/ListedCompany/GetCompanyProfiles` | GET | Get all listed companies with basic info |
| `/ListedCompany/GetCompanyProfilesDetail` | GET | Get detailed company profile including board members and shareholders |
| `/ListedCompany/GetAnnouncement` | GET | Company announcements and disclosures |
| `/ListingActivity/GetIssuedHistory` | GET | Corporate action history (splits, dividends, rights issues) |

### 5. Corporate Actions & Activities

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/Home/GetRelistingData` | GET | Relisting activities data |
| `/Home/GetUmaData` | GET | Unusual Market Activity (UMA) notifications |
| `/Home/GetSuspendData` | GET | Trading suspension data |
| `/Home/GetCalendar` | GET | Market calendar and corporate actions schedule |

### 6. Financial Data & Statistics

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/DigitalStatistic/GetApiDataPaginated` | GET | Financial ratios and financial data of listed companies |
| `/ExchangeMember/GetBrokerSearch` | GET | Exchange member/broker directory |

### 7. News & Announcements

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/NewsAnnouncement/GetNewsSearch` | GET | News articles and headlines |
| `/NewsAnnouncement/GetEtdTd` | GET | ETD (Efek Tidak Dijamin) and TD (Transaksi Dipisahkan) announcements |
| `/home/content` | GET | General content including banners and featured news |

### 8. Static Data

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/Footer` | GET | Footer menu and links |
| `/Home/SocialMedia` | GET | IDX social media links |

## Common Parameters

### Pagination Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `start` | integer | Starting index for pagination (0-based) |
| `length` | integer | Number of results per page |
| `pageSize` | integer | Number of results per page (alternative) |
| `indexFrom` | integer | Starting index (0-based, alternative) |
| `pageNumber` | integer | Page number (1-based) |

### Date Range Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `dateFrom` | string | Start date in YYYYMMDD format |
| `dateTo` | string | End date in YYYYMMDD format |
| `date` | string | Reference date in YYYYMMDD format |

### Language Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `language` | string | Language code (`id-id` or `en-us`) |
| `locale` | string | Locale code (`id-id` or `en-us`) |
| `lang` | string | Language code (`id` or `en`) |

### Chart Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `indexCode` | string | Index code (`COMPOSITE`, `LQ45`, `JII70`, etc.) |
| `period` | string | Time period (`1D`, `1W`, `1M`, `3M`, `6M`, `1Y`, `5Y`) |

### Company Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `KodeEmiten` | string | Stock code (e.g., `BBRI`, `TLKM`) |
| `emitenType` | string | Type of emiten/securities |
| `caType` | string | Corporate action type for history queries |

### Financial Data Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `urlName` | string | Data type identifier (e.g., `LINK_FINANCIAL_DATA_RATIO`) |
| `periodQuarter` | integer | Quarter (1-4) |
| `periodYear` | integer | Year (e.g., 2024) |
| `type` | string | Period type (`yearly`, `quarterly`) |
| `cumulative` | boolean | Cumulative data flag |

### Broker Search Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `option` | integer | Search option (0 = all) |
| `license` | string | License type filter |

## Response Formats

### Company Profile (Basic)
```json
{
  "KodeEmiten": "AALI",
  "NamaEmiten": "Astra Agro Lestari Tbk",
  "Sektor": "Barang Konsumen Primer",
  "SubSektor": "Makanan & Minuman",
  "Industri": "Produk Makanan Pertanian",
  "SubIndustri": "Perkebunan & Tanaman Pangan",
  "PapanPencatatan": "Utama",
  "TanggalPencatatan": "1997-12-09T00:00:00",
  "Alamat": "...",
  "Telepon": "...",
  "Email": "...",
  "Website": "...",
  "NPWP": "...",
  "EfekEmiten_Saham": true,
  "EfekEmiten_Obligasi": false,
  "Logo": "/Portals/0/StaticData/ListedCompanies/LogoEmiten/AALI.jpg"
}
```

### Company Profile (Detailed)
```json
{
  "Profiles": [...],
  "Sekretaris": [...],
  "Direktur": [...],
  "Komisaris": [...],
  "KomiteAudit": [...],
  "PemegangSaham": [...]
}
```

### Broker Data
```json
{
  "Code": "XC",
  "Name": "AJAIB SEKURITAS ASIA",
  "License": "Penjamin Emisi Efek, Perantara Pedagang Efek"
}
```

### Financial Ratio Data
```json
{
  "KodeEmiten": "AALI",
  "NamaEmiten": "Astra Agro Lestari Tbk",
  "Assets": 123456789000,
  "Liabilities": 45678900000,
  "Equity": 77777778000,
  "Revenue": 98765432100,
  "NetIncome": 12345678900,
  "ROE": 0.1587,
  "ROA": 0.0999,
  "EPS": 1234.56,
  "PER": 8.5,
  "PBV": 1.2,
  "DER": 0.59
}
```

### Corporate Action History
```json
{
  "KodeEmiten": "BBRI",
  "NamaEmiten": "Bank Rakyat Indonesia",
  "JenisCorporateAction": "Dividen",
  "TanggalPengumuman": "2024-03-15",
  "TanggalRecording": "2024-03-28",
  "TanggalPembayaran": "2024-04-15",
  "DividenCash": 150.0,
  "DividenShare": 0
}
```

## Usage Examples

### Basic Usage

```python
from idx_client import IDXClient

# Initialize client
client = IDXClient()

# Get market indices
indices = client.get_index_list()

# Get top gainers
gainers = client.get_top_gainers(limit=10)

# Get company announcements
announcements = client.get_announcements(emiten_code="BBRI", page_size=20)
```

### Company Profiles

```python
# Get all listed companies
companies = client.get_company_profiles()

# Get detailed profile for specific company
details = client.get_company_detail("BBRI")
print(details['Profiles'][0]['NamaEmiten'])
print(details['Direktur'])  # Board of directors
print(details['PemegangSaham'])  # Shareholders
```

### Financial Data

```python
# Get financial ratios
financial_data = client.get_financial_data(
    period_year=2024,
    period_quarter=4,
    data_type="yearly"
)

# Search for specific company
for item in financial_data['data']:
    if item['KodeEmiten'] == 'BBRI':
        print(f"ROE: {item['ROE']}")
        print(f"PER: {item['PER']}")
```

### Broker Data

```python
# Get all brokers
brokers = client.get_brokers()
for broker in brokers['data']:
    print(f"{broker['Code']}: {broker['Name']} ({broker['License']})")
```

### Corporate Actions

```python
# Get corporate action history
history = client.get_issued_history(
    date_from="20240101",
    date_to="20241231",
    ca_type="Dividend"  # or empty for all
)
```

## Client Configuration

The `IDXClient` supports configuration for different use cases:

```python
from scripts.idx_client import IDXClient

# Default configuration (1 second delay)
client = IDXClient()

# For heavy data fetching (recommended for financial data)
client = IDXClient(
    delay=2.0,        # 2 seconds between requests
    max_retries=3,    # Retry failed requests
    timeout=30        # Request timeout
)

# For quick single requests
client = IDXClient(delay=0.5)
```

### Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `delay` | float | 1.0 | Seconds between requests |
| `max_retries` | int | 3 | Retry attempts for failed requests |
| `timeout` | int | 30 | Request timeout in seconds |

## Rate Limiting

The IDX API has rate limiting to prevent abuse. Different endpoints have different limits:

| Endpoint Category | Recommended Delay | Notes |
|------------------|------------------|-------|
| Market Data (GetIndexList, GetTop*) | 1.0s | Standard endpoints |
| Company Profiles | 1.0s | GetCompanyProfiles |
| Financial Data | 2.0-3.0s | DigitalStatistic - strictest limit |
| Announcements | 1.0s | GetAnnouncement |
| News & Calendar | 1.0s | General content |

**Important Notes:**
- The client automatically adds delays between requests
- Failed requests are automatically retried with exponential backoff
- The `DigitalStatistic/GetApiDataPaginated` endpoint (financial data) requires longer delays
- If you get 403 errors, increase the delay parameter

## Error Handling

Common HTTP status codes:
- `200` - Success
- `403` - Forbidden (rate limited or Cloudflare block)
- `429` - Too Many Requests (rate limit exceeded)
- `503` - Service Unavailable (temporary issue)
- `404` - Endpoint not found
- `400` - Bad Request (invalid parameters)

### Handling Rate Limits

```python
from requests import RequestException

try:
    # For financial data, use longer delay
    client = IDXClient(delay=2.0, max_retries=3)
    data = client.get_financial_data(period_year=2024, period_quarter=4)
except RequestException as e:
    if "403" in str(e):
        print("Rate limited. Try increasing delay: client = IDXClient(delay=3.0)")
    else:
        print(f"API Error: {e}")
```

## Data Types

### Security Types
- `STOCK` / `Saham` - Stocks
- `BOND` / `Obligasi` - Bonds
- `ETF` - Exchange Traded Funds
- `DIRE` - Dana Investasi Real Estat (Real Estate Investment Fund)
- `ABS` - Asset Backed Securities
- `GOV` - Government Bonds
- `CORP` - Corporate Bonds
- `FUTURES` - Futures contracts
- `WARRANT` / `Waran` - Warrants
- `RIGHTS` / `HMETD` - Rights issues

### Index Codes
- `COMPOSITE` - IDX Composite (main index)
- `LQ45` - Liquid 45 index
- `JII70` - Jakarta Islamic Index 70
- `KOMPAS100` - Kompas 100 index
- `SRIKEHATI` - SRI-Kehati Index
- `IDX30` - IDX 30 index
- `IDXBUMN20` - IDX BUMN 20

### Board Types
- `Utama` - Main board
- `Pengembangan` - Development board
- `Pemantauan Khusus` - Special monitoring board
- `Ekonomi Baru` - New economy board

### Corporate Action Types
- `Dividen` - Dividend
- `StockSplit` - Stock split
- `ReverseStock` - Reverse stock split
- `RightsIssue` - Rights issue
- `BonusShare` - Bonus share
- `Warrant` - Warrant

## Scripts Included

- `idx_client.py` - Main Python client class
- `fetch_stock_data.py` - Fetch and export stock data
- `fetch_announcements.py` - Fetch company announcements
- `fetch_index_chart.py` - Fetch and visualize index charts
- `fetch_company_profiles.py` - Fetch company profiles and details
- `fetch_financial_data.py` - Fetch financial ratios and data
- `fetch_brokers.py` - Fetch broker/exchange member data
- `fetch_corporate_actions.py` - Fetch corporate action history
- `market_screener.py` - Screen stocks based on criteria

## References

- [IDX Official Website](https://www.idx.co.id)
- See `references/schema.md` for detailed API schema documentation
