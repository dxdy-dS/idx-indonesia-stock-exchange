# IDX Indonesia Stock Exchange API Skill

A comprehensive Python toolkit for accessing the Indonesia Stock Exchange (IDX/Bursa Efek Indonesia) public API.

## Features

- **Complete API Coverage**: Access all major IDX API endpoints
- **Market Data**: Real-time and historical index data, stock prices, trading volumes
- **Top Movers**: Track gainers, losers, most active stocks
- **Company Profiles**: Full company information, board members, shareholders
- **Financial Data**: Financial ratios, balance sheets, income statements
- **Corporate Actions**: Dividends, stock splits, rights issues
- **Broker Data**: Exchange member directory
- **News & Calendar**: Market news and event calendar
- **Data Export**: Export data to CSV, JSON, Markdown formats
- **Visualization**: Plot index charts (requires matplotlib)

## Installation

1. Clone or copy this skill directory
2. Install required dependencies:

```bash
pip install -r requirements.txt
```

> **Note**: The IDX API is protected by Cloudflare. The `curl_cffi` package is **required** to bypass this protection.
> 
> ```bash
> pip install curl-cffi
> ```
> 
> Without `curl_cffi`, you will get **403 Forbidden errors**.

## Quick Start

### Client Configuration

The `IDXClient` supports several configuration options:

```python
from scripts.idx_client import IDXClient

# Basic usage (1 second delay between requests)
client = IDXClient()

# For endpoints with stricter rate limiting (like financial data)
# Use longer delay and more retries
client = IDXClient(
    delay=2.0,        # 2 seconds between requests
    max_retries=3,    # Retry up to 3 times on failure
    timeout=30        # 30 second request timeout
)

# Get market indices
indices = client.get_index_list()
```

**Client Parameters:**
- `delay` (float): Seconds to wait between requests. Default: 1.0
- `max_retries` (int): Number of retry attempts on failure. Default: 3
- `timeout` (int): Request timeout in seconds. Default: 30

> **Tip**: The `DigitalStatistic/GetApiDataPaginated` endpoint (financial data) has stricter rate limiting. 
> Use `delay=2.0` or higher when fetching financial data.


### Using the Client Library

```python
from scripts.idx_client import IDXClient

# Initialize client
client = IDXClient()

# Get market indices
indices = client.get_index_list()
for idx in indices:
    print(f"{idx.code}: {idx.current} ({idx.percent})")

# Get company profiles
companies = client.get_company_profiles()
print(f"Total listed companies: {companies['recordsTotal']}")

# Get detailed company info
detail = client.get_company_detail("BBRI")
print(detail['Profiles'][0]['NamaEmiten'])
print(detail['Direktur'])  # Board of directors
print(detail['PemegangSaham'])  # Shareholders

# Get financial data
financials = client.get_financial_data(period_year=2024, period_quarter=4)
for item in financials['data'][:5]:
    print(f"{item['KodeEmiten']}: ROE={item['ROE']:.2%}, PER={item['PER']:.2f}")

# Get corporate actions
actions = client.get_issued_history(
    date_from="20240101",
    date_to="20241231"
)

# Get announcements with filters
announcements = client.get_announcements(
    kode_emiten="BBRI",           # Filter by stock code
    date_from="20240101",         # Start date
    date_to="20241231",           # End date
    keyword="dividen",            # Search keyword
    page_size=50
)

# Search announcements by keyword
inet_announcements = client.get_announcements(
    keyword="INET",
    page_size=10
)

# Get market calendar
calendar = client.get_market_calendar(
    range_type="m",               # m=month, w=week, d=day
    date="20260205",              # Reference date
    code="INET",                  # Filter by stock code
    start=0,
    length=100
)

# Get daily calendar for specific date
daily_calendar = client.get_market_calendar(
    range_type="d",
    date="20260205"
)
```

### Using Command-Line Scripts

#### Stock Data

```bash
# Get top gainers
python scripts/fetch_stock_data.py --type gainers --limit 10

# Get all data types and export to JSON
python scripts/fetch_stock_data.py --type all --format json --output stocks.json

# Get top volume stocks
python scripts/fetch_stock_data.py --type volume --limit 50 --output volume.csv
```

#### Company Profiles

```bash
# Get all companies
python scripts/fetch_company_profiles.py --all --output companies.csv

# Get detailed profile for specific company
python scripts/fetch_company_profiles.py --detail BBRI

# Filter by sector
python scripts/fetch_company_profiles.py --all --sector "Keuangan" --output banks.csv

# Search companies
python scripts/fetch_company_profiles.py --all --search "bank" --format json
```

#### Financial Data

```bash
# Get all financial data for 2024
python scripts/fetch_financial_data.py --year 2024 --quarter 4 --type yearly

# Get data for specific company
python scripts/fetch_financial_data.py --emiten BBRI --year 2024

# Top companies by ROE
python scripts/fetch_financial_data.py --top-roe 20 --year 2024

# Most undervalued companies (lowest PER)
python scripts/fetch_financial_data.py --top-per 20 --year 2024

# Export to CSV
python scripts/fetch_financial_data.py --year 2024 --output financials.csv
```

#### Corporate Actions

```bash
# Get all corporate actions in date range
python scripts/fetch_corporate_actions.py --date-from 20240101 --date-to 20241231

# Get dividends for specific company
python scripts/fetch_corporate_actions.py --emiten BBRI --type Dividend

# Get upcoming corporate actions
python scripts/fetch_corporate_actions.py --upcoming

# Export dividends
python scripts/fetch_corporate_actions.py --type Dividend --output dividends.csv
```

#### Announcements

```bash
# Get latest announcements
python scripts/fetch_announcements.py --limit 20

# Get announcements for specific stock with date range
python scripts/fetch_announcements.py --emiten BBRI --date-from 20240101 --date-to 20241231

# Search for dividend announcements (API-side keyword search)
python scripts/fetch_announcements.py --keyword "dividen" --limit 50

# Search for specific stock keyword
python scripts/fetch_announcements.py --keyword "INET" --limit 10

# Client-side filtering (search in title/subject)
python scripts/fetch_announcements.py --search "dividen" --format markdown

# Get English announcements
python scripts/fetch_announcements.py --language en-us --format json --output news.json
```

#### Market Calendar

```bash
# Get daily calendar
python scripts/fetch_calendar.py --date 20260205 --range d

# Get weekly calendar
python scripts/fetch_calendar.py --range w --output weekly_calendar.csv

# Get monthly calendar
python scripts/fetch_calendar.py --range m --limit 50

# Get calendar for specific stock
python scripts/fetch_calendar.py --code INET --date 20260205 --range m

# Search calendar events
python scripts/fetch_calendar.py --search "RUPS" --date 20260205 --range m
```

#### Broker Data

```bash
# Get all brokers
python scripts/fetch_brokers.py --output brokers.csv

# Search brokers
python scripts/fetch_brokers.py --search "BCA"
```

#### Announcements

```bash
# Get latest announcements
python scripts/fetch_announcements.py --limit 20

# Search for dividend announcements
python scripts/fetch_announcements.py --search "dividend" --format markdown

# Get English announcements for specific company
python scripts/fetch_announcements.py --emiten BBRI --language en-us
```

#### Index Charts

```bash
# Get 1-month chart for COMPOSITE index
python scripts/fetch_index_chart.py --index COMPOSITE --period 1M

# Get 1-year chart and export
python scripts/fetch_index_chart.py --index LQ45 --period 1Y --output chart.json

# Plot chart (requires matplotlib)
python scripts/fetch_index_chart.py --index COMPOSITE --period 1D --plot
```

#### Market Screener

```bash
# Screen gaining stocks with minimum 5% change
python scripts/market_screener.py --gainers-only --min-change 5

# Screen by volume and frequency
python scripts/market_screener.py --min-volume 1000000 --min-frequency 1000

# Price range filter
python scripts/market_screener.py --price-range 100 1000 --min-change 2

# Most active stocks
python scripts/market_screener.py --most-active --limit 30
```

## API Endpoints Covered

### Market Data
- `GetIndexList` - Market indices (COMPOSITE, LQ45, etc.)
- `GetIndexChart` - Historical index chart data
- `GetIndexSummary` - Detailed index trading statistics
- `GetTradeSummary` - Trading summary by security type
- `GetBondSummary` - Bond trading summary
- `GetDerivativeSummary` - Derivatives trading summary

### Stock Rankings
- `GetTopValue` - Top stocks by trading value
- `GetTopVolume` - Top stocks by trading volume
- `GetTopGainer` - Top gaining stocks
- `GetTopFrequent` - Most frequently traded stocks

### Company Information
- `GetCompanyProfiles` - All listed companies
- `GetCompanyProfilesDetail` - Detailed company profile with board and shareholders
- `GetAnnouncement` - Company announcements and disclosures
- `GetIssuedHistory` - Corporate action history

### Corporate Actions
- `GetRelistingData` - Relisting activities
- `GetUmaData` - Unusual Market Activity notifications
- `GetSuspendData` - Trading suspension data
- `GetCalendar` - Market calendar

### Financial Data
- `GetApiDataPaginated` - Financial ratios and financial data
- `GetBrokerSearch` - Exchange member/broker directory

### News & Content
- `GetNewsSearch` - IDX news articles
- `GetEtdTd` - ETD/TD announcements
- `GetHomeContent` - Home page content

## Project Structure

```
idx-indonesia-stock-exchange/
├── SKILL.md                    # Main skill documentation with YAML frontmatter
├── README.md                   # This file
├── requirements.txt            # Python dependencies
├── scripts/
│   ├── __init__.py            # Package initialization
│   ├── idx_client.py          # Main API client class
│   ├── fetch_stock_data.py    # Stock data export tool
│   ├── fetch_announcements.py # Announcements export tool
│   ├── fetch_index_chart.py   # Chart data tool
│   ├── fetch_company_profiles.py  # Company profiles tool
│   ├── fetch_financial_data.py    # Financial ratios tool
│   ├── fetch_brokers.py           # Broker data tool
│   ├── fetch_corporate_actions.py # Corporate actions tool
│   └── market_screener.py     # Stock screening tool
└── references/
    └── schema.md              # Complete API schema documentation
```

## Data Classes

### StockData

```python
@dataclass
class StockData:
    code: str           # Stock code (e.g., "BBRI")
    price: float        # Current price
    change: float       # Price change (points)
    percent: float      # Percentage change
    volume: float       # Trading volume
    value: float        # Trading value
    frequency: float    # Number of transactions
    
    @property
    def is_gainer(self) -> bool
    @property
    def is_loser(self) -> bool
```

### IndexData

```python
@dataclass
class IndexData:
    code: str      # Index code (e.g., "COMPOSITE")
    closing: str   # Previous closing value
    change: str    # Point change
    percent: str   # Percentage change
    current: str   # Current value
    time: str      # Last update time
```

## Supported Indices

- `COMPOSITE` - IDX Composite (main index)
- `LQ45` - Liquid 45 index
- `JII70` - Jakarta Islamic Index 70
- `KOMPAS100` - Kompas 100 index
- `SRIKEHATI` - SRI-Kehati Index
- `IDX30` - IDX 30 index
- `IDXBUMN20` - IDX BUMN 20

## Chart Periods

- `1D` - 1 Day
- `1W` - 1 Week
- `1M` - 1 Month
- `3M` - 3 Months
- `6M` - 6 Months
- `1Y` - 1 Year
- `5Y` - 5 Years

## Board Types

- `Utama` - Main board
- `Pengembangan` - Development board
- `Pemantauan Khusus` - Special monitoring board
- `Ekonomi Baru` - New economy board

## Corporate Action Types

- `Dividend` - Dividend payments
- `StockSplit` - Stock splits
- `ReverseStock` - Reverse stock splits
- `RightsIssue` - Rights issues (HMETD)
- `BonusShare` - Bonus shares
- `Warrant` - Warrant issues

## Financial Ratios

- `ROE` - Return on Equity
- `ROA` - Return on Assets
- `EPS` - Earnings Per Share
- `PER` - Price to Earnings Ratio
- `PBV` - Price to Book Value
- `DER` - Debt to Equity Ratio
- `CurrentRatio` - Current Assets / Current Liabilities
- `GrossMargin` - Gross Profit / Revenue
- `OperatingMargin` - Operating Profit / Revenue
- `NetMargin` - Net Income / Revenue

## Error Handling

The client handles common HTTP errors:

```python
from requests import RequestException

try:
    data = client.get_index_list()
except RequestException as e:
    print(f"API Error: {e}")
```

## Rate Limiting

The IDX API has rate limiting to prevent abuse. Different endpoints have different limits:

| Endpoint | Delay Recommended | Notes |
|----------|------------------|-------|
| General endpoints | 1 second | Home, TradingSummary, etc. |
| Company profiles | 1 second | GetCompanyProfiles |
| Financial data | 2-3 seconds | DigitalStatistic endpoint is stricter |
| Announcements | 1 second | GetAnnouncement |

**Best practices:**
- Use the built-in `delay` parameter in `IDXClient`
- The client has automatic retry with exponential backoff
- Cache responses when possible
- Avoid concurrent requests to the same endpoint

## Troubleshooting

### 403 Forbidden Error

If you encounter a `403 Forbidden` error, several things could be wrong:

**1. Missing curl_cffi**
```bash
pip install curl-cffi
```

**2. Rate limiting**
The API is blocking you for making requests too fast. Increase the delay:
```python
client = IDXClient(delay=2.0)  # 2 seconds between requests
```

**3. Specific endpoint restrictions**
The `DigitalStatistic/GetApiDataPaginated` (financial data) endpoint has stricter protection:
```python
# Use longer delay for financial data
client = IDXClient(delay=2.0, max_retries=3)
```

### Import Error for curl_cffi

If you get an import error for `curl_cffi`, you may need to install additional system dependencies:

**Ubuntu/Debian:**
```bash
sudo apt-get install libcurl4-openssl-dev libssl-dev
```

**macOS:**
```bash
brew install curl openssl
```

**Windows:**
Pre-built wheels are available, so `pip install curl-cffi` should work directly.

### Rate Limiting (429 Error)

If you receive a 429 Too Many Requests error:
- **Increase delay**: `client = IDXClient(delay=2.0)`
- **Add retries**: `client = IDXClient(max_retries=5)`
- **Use smaller page sizes** when fetching financial data
- **Add longer delays between pages** in your own code

### Financial Data Fetching Failures

The financial data endpoint (`DigitalStatistic/GetApiDataPaginated`) is the most restricted:

```python
from scripts.idx_client import IDXClient

# Use longer delay for financial data
client = IDXClient(delay=2.0, max_retries=3)

# Fetch with smaller page size
data = client.get_financial_data(
    period_year=2024,
    period_quarter=4,
    data_type='yearly',
    page_size=50  # Smaller pages
)
```

If you still get 403 errors:
1. Wait a few minutes before trying again
2. Use the `fetch_financial_data.py` script which has built-in delays
3. Try fetching during off-peak hours

## License

This skill is provided as-is for educational and research purposes.

## Disclaimer

This is an unofficial API client. The data is provided by Indonesia Stock Exchange (IDX) 
and subject to their terms of use. Always verify critical financial data with official sources.

## See Also

- [IDX Official Website](https://www.idx.co.id)
- `references/schema.md` - Complete API schema documentation
- `SKILL.md` - Skill metadata and usage guidelines
