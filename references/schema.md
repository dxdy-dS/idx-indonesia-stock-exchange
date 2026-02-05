# IDX API Schema Documentation

Complete reference for IDX (Indonesia Stock Exchange) API endpoints, request parameters, and response schemas.

## Table of Contents

1. [Base Configuration](#base-configuration)
2. [Market Index Endpoints](#market-index-endpoints)
3. [Trading Summary Endpoints](#trading-summary-endpoints)
4. [Top Movers Endpoints](#top-movers-endpoints)
5. [Company Profiles & Data Endpoints](#company-profiles--data-endpoints)
6. [Corporate Actions Endpoints](#corporate-actions-endpoints)
7. [Financial Data Endpoints](#financial-data-endpoints)
8. [Exchange Member Endpoints](#exchange-member-endpoints)
9. [News & Calendar Endpoints](#news--calendar-endpoints)
10. [Static Content Endpoints](#static-content-endpoints)

---

## Base Configuration

- **Base URL**: `https://www.idx.co.id/primary`
- **Protocol**: HTTPS
- **Data Format**: JSON
- **Encoding**: UTF-8
- **Rate Limit**: Not specified (use reasonable delays)

### Common Headers

```http
Accept: application/json, text/plain, */*
Accept-Language: en-US,en;q=0.9,id;q=0.8
Referer: https://www.idx.co.id/
User-Agent: Mozilla/5.0 (compatible; IDX-API-Client/1.0)
```

---

## Market Index Endpoints

### Get Index List

Returns current values for all market indices.

**Endpoint**: `GET /home/GetIndexList`

**Parameters**: None

**Response Schema**:
```json
[
  {
    "IndexCode": "string",
    "Closing": "string",
    "Change": "string",
    "Percent": "string",
    "Current": "string",
    "Time": "string"
  }
]
```

---

### Get Index Summary

Returns detailed index summaries with trading statistics.

**Endpoint**: `GET /TradingSummary/GetIndexSummary`

**Parameters**:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `start` | integer | No | 0 | Starting index |
| `length` | integer | No | 9999 | Number of results |

**Response Schema**:
```json
{
  "draw": 0,
  "recordsTotal": 0,
  "recordsFiltered": 0,
  "data": [
    {
      "IndexCode": "string",
      "IndexName": "string",
      "PreviousClose": 0.0,
      "Open": 0.0,
      "High": 0.0,
      "Low": 0.0,
      "Close": 0.0,
      "Change": 0.0,
      "PercentChange": 0.0,
      "Volume": 0.0,
      "Value": 0.0,
      "Frequency": 0.0
    }
  ]
}
```

---

### Get Index Chart

Returns historical chart data for a specific index.

**Endpoint**: `GET /helper/GetIndexChart`

**Parameters**:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `indexCode` | string | Yes | Index code (COMPOSITE, LQ45, etc.) |
| `period` | string | Yes | Time period (1D, 1W, 1M, 3M, 6M, 1Y, 5Y) |

**Response Schema**:
```json
{
  "ChartData": [
    {
      "Date": 1770282000000,
      "XLabel": "string",
      "Close": 8154.727,
      "Open": 8150.0,
      "High": 8160.0,
      "Low": 8145.0,
      "Volume": 1000000
    }
  ]
}
```

---

## Trading Summary Endpoints

### Get Trade Summary

Returns trading summary grouped by security type.

**Endpoint**: `GET /Home/GetTradeSummary`

**Parameters**:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `lang` | string | No | `id` | Language code (id, en) |

**Response Schema**:
```json
[
  {
    "DESCRIPTION": "string",
    "Volume": 0.0,
    "Value": 0.0,
    "Frequency": 0.0,
    "Dates": "string"
  }
]
```

---

### Get Bond Summary

Returns bond trading summary by category.

**Endpoint**: `GET /Home/GetBondSummary`

**Parameters**: None

**Response Schema**:
```json
[
  {
    "DESCRIPTION": "string",
    "Volume": 0.0,
    "Frequency": 0.0
  }
]
```

**Bond Categories**: `GOV`, `CORP`, `ABS`

---

### Get Derivative Summary

Returns derivatives trading summary.

**Endpoint**: `GET /Home/GetDerivativeSummary`

**Parameters**: None

**Response Schema**:
```json
[
  {
    "DESCRIPTION": "string",
    "Volume": 0.0,
    "Frequency": 0.0
  }
]
```

---

## Top Movers Endpoints

### Common Response Schema

```json
[
  {
    "Code": "string",
    "Price": 0.0,
    "Change": 0.0,
    "Percent": 0.0,
    "Volume": 0.0,
    "Value": 0.0,
    "Frequency": 0.0
  }
]
```

### Get Top Value
**Endpoint**: `GET /Home/GetTopValue`  
**Parameters**: `resultCount` (integer, default: 7)

### Get Top Volume
**Endpoint**: `GET /Home/GetTopVolume`  
**Parameters**: `resultCount` (integer, default: 7)

### Get Top Gainer
**Endpoint**: `GET /Home/GetTopGainer`  
**Parameters**: `resultCount` (integer, default: 7)

### Get Top Frequent
**Endpoint**: `GET /Home/GetTopFrequent`  
**Parameters**: `resultCount` (integer, default: 7)

---

## Company Profiles & Data Endpoints

### Get Company Profiles

Returns all listed companies with basic information.

**Endpoint**: `GET /ListedCompany/GetCompanyProfiles`

**Parameters**:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `start` | integer | No | 0 | Starting index |
| `length` | integer | No | 9999 | Number of results |

**Response Schema**:
```json
{
  "draw": 0,
  "recordsTotal": 957,
  "recordsFiltered": 957,
  "data": [
    {
      "KodeEmiten": "string",
      "NamaEmiten": "string",
      "Sektor": "string",
      "SubSektor": "string",
      "Industri": "string",
      "SubIndustri": "string",
      "PapanPencatatan": "string",
      "TanggalPencatatan": "string",
      "Alamat": "string",
      "Telepon": "string",
      "Email": "string",
      "Website": "string",
      "NPWP": "string",
      "BAE": "string",
      "KegiatanUsahaUtama": "string",
      "EfekEmiten_Saham": true,
      "EfekEmiten_Obligasi": false,
      "EfekEmiten_ETF": false,
      "Logo": "string"
    }
  ]
}
```

**Board Types (Papan Pencatatan)**:
- `Utama` - Main board
- `Pengembangan` - Development board
- `Pemantauan Khusus` - Special monitoring board
- `Ekonomi Baru` - New economy board

---

### Get Company Profiles Detail

Returns detailed company profile including board members and shareholders.

**Endpoint**: `GET /ListedCompany/GetCompanyProfilesDetail`

**Parameters**:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `KodeEmiten` | string | Yes | - | Stock code |
| `language` | string | No | `id-id` | Language code |

**Response Schema**:
```json
{
  "ResultCount": 1,
  "Search": {
    "KodeEmiten": "string",
    "EmitenType": "string",
    "indexfrom": 1,
    "pagesize": 1
  },
  "Profiles": [...],
  "Sekretaris": [
    {
      "Nama": "string",
      "Telepon": "string",
      "Website": "string",
      "Email": "string",
      "Fax": "string",
      "HP": "string"
    }
  ],
  "Direktur": [
    {
      "Nama": "string",
      "Jabatan": "string",
      "Afiliasi": true
    }
  ],
  "Komisaris": [
    {
      "Nama": "string",
      "Jabatan": "string",
      "Independen": true
    }
  ],
  "KomiteAudit": [
    {
      "Jabatan": "string",
      "Nama": "string"
    }
  ],
  "PemegangSaham": [
    {
      "Jumlah": 0.0,
      "Kategori": "string",
      "Nama": "string",
      "Pengendali": true,
      "Persentase": 0.0
    }
  ]
}
```

---

### Get Announcement

Returns company announcements and disclosures.

**Endpoint**: `GET /ListedCompany/GetAnnouncement`

**Parameters**:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `pageSize` | integer | No | 10 | Results per page |
| `indexFrom` | integer | No | 0 | Starting index |
| `language` | string | No | `id-id` | Language code (`id-id` or `en-us`) |
| `kodeEmiten` | string | No | - | Filter by stock code (e.g., "BBRI", "TLKM") |
| `emitenType` | string | No | `*` | Filter by emiten type (`*` for all) |
| `dateFrom` | string | No | `19010101` | Start date (YYYYMMDD) |
| `dateTo` | string | No | today | End date (YYYYMMDD) |
| `keyword` | string | No | - | Search keyword for filtering |

**Usage Examples:**

```bash
# Get BBRI announcements in 2024
GET /ListedCompany/GetAnnouncement?kodeEmiten=BBRI&dateFrom=20240101&dateTo=20241231

# Search for dividend announcements
GET /ListedCompany/GetAnnouncement?keyword=dividen&pageSize=50

# Search for specific stock keyword
GET /ListedCompany/GetAnnouncement?keyword=INET&pageSize=10

# Combined filters
GET /ListedCompany/GetAnnouncement?kodeEmiten=BBRI&keyword=dividen&dateFrom=20240101&dateTo=20241231
```

**Response Schema**:
```json
{
  "ResultCount": 0,
  "SearchParams": {
    "DateFrom": "string",
    "DateTo": "string",
    "Query": "string",
    "Language": "string",
    "KodeEmiten": "string",
    "EmitenType": "string",
    "SortOrder": "string",
    "SortColumn": "string",
    "indexfrom": 0,
    "pagesize": 0
  },
  "Replies": [
    {
      "pengumuman": {
        "Id2": "string",
        "EfekEmiten_DIRE": false,
        "EfekEmiten_DINFRA": false,
        "Id": 0,
        "FinalId": null,
        "OldFinalId": 0,
        "NoPengumuman": "string",
        "TglPengumuman": "string",
        "JudulPengumuman": "string",
        "JenisPengumuman": "string",
        "Kode_Emiten": "string",
        "CreatedDate": "string",
        "Form_Id": "string",
        "PerihalPengumuman": "string",
        "JMSXGroupID": "string",
        "Divisi": "string",
        "KodeDivisi": "string",
        "JenisEmiten": "string",
        "EfekEmiten_Saham": false,
        "EfekEmiten_Obligasi": false,
        "EfekEmiten_EBA": false,
        "EfekEmiten_ETF": false,
        "EfekEmiten_SPEI": false
      },
      "attachments": [
        {
          "Id": 0,
          "PDFFilename": "string",
          "FullSavePath": "string",
          "JMSXGroupID": "string",
          "CorrelationID": "string",
          "IsAttachment": false,
          "OriginalFilename": "string"
        }
      ]
    }
  ]
}
```

---

## Corporate Actions Endpoints

### Get Issued History

Returns corporate action history (splits, dividends, rights issues).

**Endpoint**: `GET /ListingActivity/GetIssuedHistory`

**Parameters**:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `caType` | string | No | - | Corporate action type |
| `dateFrom` | string | Yes | - | Start date (YYYYMMDD) |
| `dateTo` | string | Yes | - | End date (YYYYMMDD) |
| `start` | integer | No | 0 | Starting index |
| `length` | integer | No | 9999 | Number of results |

**Note**: This endpoint provides stock-related corporate actions data. The available fields may vary by action type.

**Corporate Action Types** (`JenisTindakan`):
- `sahamBonus` - Bonus shares (dividen saham)
- `stockSplit` - Stock split
- `reverseStock` - Reverse stock split
- `hmetd` - Rights issue (HMETD)
- `tanpaHmetd` - Without HMETD
- `waran` - Warrant issue
- `ipo` - Initial Public Offering
- `partialDelisting` - Partial delisting
- `partialRelisting` - Partial relisting
- `delist` - Delisting
- `kurangModal` - Capital reduction
- `Dividen` - Dividend (saham/dividen tunai)

**Response Schema**:
```json
{
  "draw": 0,
  "recordsTotal": 0,
  "recordsFiltered": 0,
  "data": [
    {
      "id": 0,
      "KodeEmiten": "string",
      "TanggalPencatatan": "string",
      "JenisTindakan": "string",
      "JumlahSaham": 0.0,
      "JumlahSahamSetelahTindakan": 0.0
    }
  ]
}
```

**Field Descriptions**:
- `id` - Record ID
- `KodeEmiten` - Stock code
- `TanggalPencatatan` - Listing/Effective date
- `JenisTindakan` - Action type (see list above)
- `JumlahSaham` - Context-dependent:
  - For **stock splits/bonus shares**: Number of shares before action
  - For **warrants**: Exercise price (in IDR)
  - For **rights issues**: Subscription ratio or price
- `JumlahSahamSetelahTindakan` - Context-dependent:
  - For **stock splits/bonus shares**: Number of shares after action
  - For **warrants**: Number of shares received upon exercise
  - For **rights issues**: New shares issued

**Important Notes**:
1. For **warrants** (`waran`), the ratio can be very high (e.g., 1 IDR → 1.5B shares) because:
   - `JumlahSaham` = Exercise price (very small number)
   - `JumlahSahamSetelahTindakan` = Shares received (very large number)
   - This represents the conversion rate, not actual share counts

2. For **stock splits** and **bonus shares**, the ratio shows the actual share multiplication:
   - Example: 100M shares → 400M shares = 4x (1:4 bonus issue)

3. For detailed **dividend** information (cash amounts, payment dates), check the company announcements endpoint (`/ListedCompany/GetAnnouncement`) with keyword "dividend" or "dividen".

---

### Get Relisting Data

Returns relisting activities data.

**Endpoint**: `GET /Home/GetRelistingData`

**Parameters**:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `pageSize` | integer | No | 10 | Results per page |
| `indexFrom` | integer | No | 0 | Starting index |

---

### Get UMA Data

Returns Unusual Market Activity (UMA) notifications.

**Endpoint**: `GET /Home/GetUmaData`

**Parameters**:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `resultCount` | integer | No | 10 | Number of results |

---

### Get Suspend Data

Returns trading suspension data.

**Endpoint**: `GET /Home/GetSuspendData`

**Parameters**:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `resultCount` | integer | No | 10 | Number of results |

---

## Financial Data Endpoints

### Get Financial Data (Digital Statistic)

Returns financial ratios and financial data of listed companies.

**Endpoint**: `GET /DigitalStatistic/GetApiDataPaginated`

**Parameters**:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `urlName` | string | Yes | - | Data type identifier |
| `periodQuarter` | integer | Yes | - | Quarter (1-4) |
| `periodYear` | integer | Yes | - | Year (YYYY) |
| `type` | string | Yes | - | `yearly` or `quarterly` |
| `isPrint` | string | No | `false` | Print flag |
| `cumulative` | string | No | `false` | Cumulative flag |
| `pageSize` | integer | No | 100 | Results per page |
| `pageNumber` | integer | No | 1 | Page number |
| `search` | string | No | - | Search keyword |
| `orderBy` | string | No | - | Sort column |

**Data Types (urlName)**:
- `LINK_FINANCIAL_DATA_RATIO` - Financial ratios

**Response Schema**:
```json
{
  "totalRecords": 0,
  "pageNumber": 1,
  "pageSize": 100,
  "data": [
    {
      "KodeEmiten": "string",
      "NamaEmiten": "string",
      "Assets": 0.0,
      "Liabilities": 0.0,
      "Equity": 0.0,
      "Revenue": 0.0,
      "GrossProfit": 0.0,
      "OperatingProfit": 0.0,
      "NetIncome": 0.0,
      "EBIT": 0.0,
      "EBITDA": 0.0,
      "ROE": 0.0,
      "ROA": 0.0,
      "EPS": 0.0,
      "PER": 0.0,
      "PBV": 0.0,
      "DER": 0.0,
      "CurrentRatio": 0.0,
      "QuickRatio": 0.0,
      "GrossMargin": 0.0,
      "OperatingMargin": 0.0,
      "NetMargin": 0.0,
      "RevenueGrowth": 0.0,
      "NetIncomeGrowth": 0.0
    }
  ]
}
```

**Financial Ratio Definitions**:
- `ROE` - Return on Equity (Net Income / Equity)
- `ROA` - Return on Assets (Net Income / Total Assets)
- `EPS` - Earnings Per Share
- `PER` - Price to Earnings Ratio
- `PBV` - Price to Book Value
- `DER` - Debt to Equity Ratio
- `CurrentRatio` - Current Assets / Current Liabilities
- `GrossMargin` - Gross Profit / Revenue
- `OperatingMargin` - Operating Profit / Revenue
- `NetMargin` - Net Income / Revenue

---

## Exchange Member Endpoints

### Get Broker Search

Returns exchange member/broker directory.

**Endpoint**: `GET /ExchangeMember/GetBrokerSearch`

**Parameters**:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `option` | integer | No | 0 | Search option |
| `license` | string | No | - | License type filter |
| `start` | integer | No | 0 | Starting index |
| `length` | integer | No | 9999 | Number of results |

**License Types**:
- `Penjamin Emisi Efek` - Underwriter
- `Perantara Pedagang Efek` - Broker/Dealer
- `Pengelola Portofolio Efek` - Portfolio Manager

**Response Schema**:
```json
{
  "draw": 0,
  "recordsTotal": 92,
  "recordsFiltered": 92,
  "data": [
    {
      "Code": "string",
      "Name": "string",
      "License": "string"
    }
  ]
}
```

---

## News & Calendar Endpoints

### Get News Search

Returns news articles and headlines.

**Endpoint**: `GET /NewsAnnouncement/GetNewsSearch`

**Parameters**:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `pageNumber` | integer | No | 1 | Page number |
| `pageSize` | integer | No | 10 | Results per page |
| `isHeadline` | integer | No | 0 | Headlines only (1=yes) |
| `locale` | string | No | `id-id` | Locale code |

---

### Get ETD/TD Announcements

Returns ETD (Efek Tidak Dijamin) or TD (Transaksi Dipisahkan) announcements.

**Endpoint**: `GET /NewsAnnouncement/GetEtdTd`

**Parameters**:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `type` | string | No | `etd` | Type (`etd` or `td`) |
| `pageSize` | integer | No | 10 | Results per page |
| `indexFrom` | integer | No | 1 | Starting index |

---

### Get Calendar

Returns market calendar and corporate actions schedule.

**Endpoint**: `GET /Home/GetCalendar`

**Parameters**:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `start` | integer | No | 0 | Starting index for pagination |
| `length` | integer | No | 9999 | Number of results to return |
| `range` | string | No | `m` | Range (`d`=day, `w`=week, `m`=month) |
| `date` | string | No | today | Reference date (YYYYMMDD) |
| `code` | string | No | - | Stock code filter (e.g., "BBRI", "INET") |
| `language` | string | No | `id-id` | Language code (`id-id` or `en-us`) |
| `search` | string | No | - | Search keyword for filtering events |

**Usage Examples:**

```bash
# Get daily calendar for specific date
GET /Home/GetCalendar?range=d&date=20260205

# Get calendar for specific stock
GET /Home/GetCalendar?code=INET&range=m&date=20260205

# Search calendar events
GET /Home/GetCalendar?search=RUPS&range=m&date=20260205

# With pagination
GET /Home/GetCalendar?start=0&length=100&range=m&date=20260205
```

**Response Schema**:
```json
{
  "request": {
    "range": "string",
    "date": "string",
    "code": "string",
    "search": "string"
  },
  "ResultCount": 0,
  "Results": [
    {
      "id": 0,
      "title": "string",
      "Jenis": "string",
      "Step": "string",
      "description": "string",
      "start": "string",
      "location": "string",
      "MonthName": "string",
      "MonthNumber": 0,
      "Year": 0,
      "TglWaktuRups": "string",
      "TglWaktuPE": "string"
    }
  ]
}
```

**Field Descriptions**:
- `title` - Stock code (e.g., "BBRI", "TLKM")
- `Jenis` - Event type (e.g., "Rencana", "rupup", "rupo")
- `Step` - Event step (e.g., "rencana", "rcnPgl", "pgl")
- `description` - Event description
- `start` - Event date (ISO format)
- `location` - Event location
- `TglWaktuRups` - RUPS date and time
- `TglWaktuPE` - Public Expose date and time

---

## Static Content Endpoints

### Get Home Content

Returns home page content including banners and featured news.

**Endpoint**: `GET /home/content`

**Parameters**:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `lang` | string | No | `id` | Language code |

---

### Get Footer

Returns footer menu and links.

**Endpoint**: `GET /Footer`

**Parameters**:

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `lang` | string | No | `id` | Language code |

---

### Get Social Media

Returns IDX social media links.

**Endpoint**: `GET /Home/SocialMedia`

**Parameters**: None

---

## Error Handling

### HTTP Status Codes

| Code | Meaning | Description |
|------|---------|-------------|
| 200 | OK | Successful request |
| 400 | Bad Request | Invalid parameters |
| 404 | Not Found | Endpoint not found |
| 429 | Too Many Requests | Rate limit exceeded |
| 503 | Service Unavailable | Temporary service issue |

### Error Response Format

```json
{
  "statusCode": 503,
  "message": "Service Unavailable"
}
```

---

## Data Types

### Number Formats

- **Prices**: Floating point, in Indonesian Rupiah (IDR)
- **Volume**: Floating point, number of shares
- **Value**: Floating point, in Indonesian Rupiah (IDR)
- **Frequency**: Floating point, number of transactions
- **Percentages**: Floating point (e.g., 1.5 = 1.5%)
- **Financial Ratios**: Floating point (e.g., 0.15 = 15%)

### Date Formats

- **ISO Format**: `2026-02-05T15:49:58`
- **Date-only**: `2026-02-05`
- **Timestamp**: Milliseconds since epoch
- **Calendar Date**: `YYYYMMDD` (e.g., `20260205`)

### Language/Locale Codes

- `id-id` / `id` - Indonesian
- `en-us` / `en` - English

---

## Index Codes Reference

| Code | Name | Description |
|------|------|-------------|
| `COMPOSITE` | IDX Composite | Main market index |
| `LQ45` | Liquid 45 | 45 most liquid stocks |
| `JII70` | Jakarta Islamic Index 70 | Sharia-compliant index |
| `KOMPAS100` | Kompas 100 | 100 stocks selected by Kompas |
| `SRIKEHATI` | SRI-Kehati | Sustainable responsible investment |
| `IDX30` | IDX 30 | 30 large-cap stocks |
| `IDXBUMN20` | IDX BUMN 20 | 20 state-owned enterprises |
