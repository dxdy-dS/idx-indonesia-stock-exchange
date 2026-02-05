# Contributing to IDX Indonesia Stock Exchange API Skill

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Table of Contents

- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Branch Naming Conventions](#branch-naming-conventions)
- [Commit Message Guidelines](#commit-message-guidelines)
- [Pull Request Process](#pull-request-process)
- [Requesting New API Endpoints](#requesting-new-api-endpoints)
- [Uploading Fetched Data](#uploading-fetched-data)

## How Can I Contribute?

### Ways to Contribute

1. **Report bugs** - Found an issue? Open a bug report
2. **Suggest enhancements** - Have an idea? Propose it
3. **Add new API endpoints** - Discovered a new endpoint? Share it
4. **Improve documentation** - Fix typos, add examples, clarify instructions
5. **Share fetched data** - Upload data from undocumented endpoints

### Reporting Bugs

Before creating a bug report:
1. Check if the issue already exists
2. Update to the latest version
3. Collect error messages and steps to reproduce

### Suggesting Enhancements

When suggesting enhancements:
1. Use a clear, descriptive title
2. Provide detailed description
3. Give specific examples
4. Explain why it would be useful

## Development Setup

### Prerequisites

- Python 3.8 or higher
- pip package manager
- Git

### Local Setup

1. Fork the repository on GitHub

2. Clone your fork:
   ```bash
   git clone https://github.com/YOUR_USERNAME/idx-indonesia-stock-exchange.git
   cd idx-indonesia-stock-exchange
   ```

3. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Verify setup:
   ```bash
   python -c "from scripts.idx_client import IDXClient; print('Setup OK')"
   ```

## Branch Naming Conventions

Use these prefixes for branch names:

| Prefix | Description | Example |
|--------|-------------|---------|
| `feature/` | New feature | `feature/add-websocket-support` |
| `bugfix/` | Bug fix | `bugfix/fix-rate-limiting` |
| `docs/` | Documentation | `docs/update-readme` |
| `api/` | New API endpoint | `api/add-streaming-quotes` |
| `data/` | Data upload | `data/inet-historical-prices` |
| `refactor/` | Code refactoring | `refactor/optimize-client` |

### Creating a Branch

```bash
# Create and switch to new branch
git checkout -b feature/your-feature-name

# Create from issue number
git checkout -b feature/issue-42-add-feature
```

## Commit Message Guidelines

Use conventional commits format:

```
type(scope): subject

body

footer
```

### Types

- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation changes
- **style**: Code style (formatting, etc.)
- **refactor**: Code refactoring
- **perf**: Performance improvements
- **test**: Adding/updating tests
- **api**: New or updated API endpoint
- **data**: Data upload or update

### Examples

```
feat(api): add WebSocket support for real-time quotes

Add WebSocket client with reconnection logic.
Closes #123
```

```
fix(client): handle 403 errors with retry

Add exponential backoff for rate limiting.
Fixes #456
```

```
api(endpoint): add GetHistoricalPrices endpoint

New endpoint for fetching OHLCV data.
Supports multiple timeframes.
```

```
data(samples): add INET historical price data

Upload 5 years of daily OHLCV data for INET.
```

## Pull Request Process

### Before Submitting

1. Sync with main branch:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

2. Run basic tests:
   ```bash
   python -m py_compile scripts/*.py
   ```

3. Update documentation if needed:
   - README.md
   - references/schema.md
   - SKILL.md

### PR Description Template

When opening a pull request, use this format:

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] API endpoint addition
- [ ] Documentation update
- [ ] Data upload
- [ ] Refactoring

## Changes Made
1. Change one
2. Change two
3. Change three

## Testing
- [ ] Tested locally
- [ ] No breaking changes
- [ ] Documentation updated

## Checklist
- [ ] Code follows project style
- [ ] Self-review completed
- [ ] Comments added for complex code
- [ ] Branch is up-to-date with main
```

### Submitting the PR

1. Push your branch:
   ```bash
   git push origin feature/your-feature-name
   ```

2. Go to GitHub and click "New Pull Request"

3. Select your fork and branch

4. Fill in the PR template

5. Link related issues: `Closes #123`

## Requesting New API Endpoints

### Opening an API Request

If you find a new IDX API endpoint:

1. Open a new issue with title: `[API Request] Endpoint name`

2. Provide this information:

```markdown
## Endpoint URL
GET /primary/EndpointName/MethodName

## Parameters
| Name | Type | Required | Description |
|------|------|----------|-------------|
| param1 | string | Yes | Description |
| param2 | integer | No | Description |

## Sample Request
https://www.idx.co.id/primary/EndpointName/MethodName?param1=value

## Sample Response
```json
{
  "field1": "value1",
  "field2": "value2"
}
```

## Use Case
Describe what this endpoint is used for
```

3. Wait for maintainer review

## Uploading Fetched Data

If you fetched data from an undocumented endpoint and want to share it:

### Step 1: Create a Data Branch

```bash
git checkout -b data/endpoint-name-description
```

### Step 2: Save Sample Data

Create a samples directory structure:

```bash
mkdir -p samples/endpoint_name
echo '{
  "endpoint": "/primary/Example/GetData",
  "dateFetched": "2024-01-15",
  "sampleResponse": {
    "data": [...]
  }
}' > samples/endpoint_name/metadata.json
```

Save the actual data (remove any sensitive info):

```bash
# Save a subset of data (first 10 records)
python scripts/fetch_script.py --limit 10 --format json > samples/endpoint_name/sample_data.json
```

### Step 3: Document the Endpoint

Add to `references/schema.md`:

```markdown
### New Endpoint Name

**Endpoint**: `GET /primary/Path/Endpoint`

**Parameters**:
| Name | Type | Required | Description |
|------|------|----------|-------------|
| param | type | Yes/No | Description |

**Response Schema**:
```json
{
  "field": "type"
}
```
```

### Step 4: Commit and Push

```bash
git add samples/endpoint_name/
git add references/schema.md
git commit -m "data: add samples for NewEndpoint API endpoint
git push origin data/endpoint-name-description
```

### Step 5: Create Pull Request

Title: `data: add samples and documentation for [EndpointName]`

Description:
```markdown
## Description
Uploaded sample data from [EndpointName] API endpoint.

## Data Included
- Sample response (10 records)
- Metadata with endpoint info
- API documentation in schema.md

## Source
Fetched on [date] using [method]
```

## Data Upload Guidelines

### What to Upload

- Sample responses from API calls
- Historical data collections
- Undocumented endpoint discoveries
- Rate limiting observations

### What NOT to Upload

- Personal API keys or credentials
- Proprietary/internal data
- Very large files (keep under 10MB)
- Sensitive financial data of individuals

### Data Format

Prefer structured formats:
- JSON for API responses
- CSV for tabular data
- Markdown for documentation

### File Naming

```
samples/
├── endpoint_name/
│   ├── metadata.json       # Endpoint info, fetch date
│   ├── sample_data.json    # Sample API response
│   └── README.md           # Description and notes
```

## Questions?

- General questions: Open a Discussion
- Bug reports: Open an Issue
- Security issues: Email maintainers directly

Thank you for contributing!
