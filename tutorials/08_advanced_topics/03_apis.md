# Lesson 17: Interacting with APIs

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 6: Advanced Python](../README.md#part-6-advanced-python) › **Lesson 17 of 26**

[⬅️ Previous: Databases & SQL endpoints](02_databases.md) · [Next: Local user interfaces ➡️](04_local_ui.md)

---
<!-- nav:end -->

## Overview
In R you might use `httr` or `httr2`. In Python the standard library is **Requests**, with `httpx` as a modern async-capable alternative.

APIs are how you pull data from SaaS tools, internal services, cloud platforms, and Microsoft Fabric itself. The hard parts are rarely the first `GET` request. They are:

- authentication;
- pagination;
- rate limits;
- retries and timeouts;
- nested JSON;
- secrets management;
- reproducibility when the API changes.

> **Fabric note:** use `notebookutils.credentials.getSecret` (or Azure Key Vault) for tokens. Never commit API keys to a notebook. Fabric also exposes a REST API for workspace/item automation.

---

## 1. A first GET request
```python
import requests

url = "https://api.github.com/repos/psf/requests"
response = None

try:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()
    print(f"Repository: {data['name']}")
    print(f"Stars: {data['stargazers_count']:,}")
except requests.RequestException as exc:
    print(f"Request failed: {exc}")
    data = {"name": "requests", "stargazers_count": 0}
```

### Always set a timeout
Without `timeout`, a request can hang indefinitely. A tuple sets connect and read timeouts separately:

```python
response = requests.get(url, timeout=(5, 30))
```

### Check the status
`raise_for_status()` raises an exception for 4xx/5xx responses. Do not assume every response is successful.

```python
if response.status_code == 200:
    payload = response.json()
else:
    print("Status:", response.status_code)
    print("Body:", response.text[:500])
```

---

## 2. Query parameters and headers
```python
params = {
    "q": "python data analysis",
    "sort": "stars",
    "order": "desc",
    "per_page": 5,
}

headers = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "python-tutorial",
}

try:
    response = requests.get(
        "https://api.github.com/search/repositories",
        params=params,
        headers=headers,
        timeout=10,
    )
    response.raise_for_status()
    results = response.json().get("items", [])
    print("Returned:", len(results))
    for item in results[:3]:
        print(item["full_name"], item["stargazers_count"])
except requests.RequestException as exc:
    print(f"Search request failed: {exc}")
    results = []
```

**Encoding note:** Requests handles URL encoding of query parameters. Do not manually concatenate `?q=...` strings.

---

## 3. Authentication
### Bearer token
```python
import os

token = os.getenv("GITHUB_TOKEN")

headers = {"Authorization": f"Bearer {token}"} if token else {}

try:
    response = requests.get(
        "https://api.github.com/user",
        headers=headers,
        timeout=10,
    )
    print("Status:", response.status_code)
except requests.RequestException as exc:
    print(f"Auth request failed: {exc}")
```

### API key in a header
```python
api_key = os.getenv("MY_API_KEY")
headers = {"X-API-Key": api_key} if api_key else {}
```

### Basic authentication
```python
from requests.auth import HTTPBasicAuth

auth = HTTPBasicAuth("username", os.getenv("API_PASSWORD", ""))
```

### Rules for secrets
1. Never hard-code a token in a notebook or script.
2. Never commit `.env` files. Add them to `.gitignore`.
3. Use environment variables locally and a secret store in production.
4. Do not print tokens or include them in error messages.
5. Rotate tokens regularly and scope them narrowly.

---

## 4. Pagination
Most APIs return one page at a time. There are three common patterns.

### Page numbers
```python
def fetch_pages(base_url, max_pages=3, page_size=100):
    rows = []
    for page in range(1, max_pages + 1):
        try:
            response = requests.get(
                base_url,
                params={"page": page, "per_page": page_size},
                timeout=10,
            )
            response.raise_for_status()
            batch = response.json()
        except requests.RequestException as exc:
            print(f"Stopped at page {page}: {exc}")
            break

        if not batch:
            break
        rows.extend(batch)
    return rows

# Example shape; not executed against a live endpoint.
# rows = fetch_pages("https://api.example.com/items")
```

### Cursor / next link
```python
def fetch_cursor(url, max_pages=3):
    rows = []
    current = url

    for _ in range(max_pages):
        if not current:
            break
        try:
            response = requests.get(current, timeout=10)
            response.raise_for_status()
            payload = response.json()
        except requests.RequestException as exc:
            print(f"Stopped: {exc}")
            break

        rows.extend(payload.get("data", []))
        current = payload.get("next")

    return rows
```

### Link headers (GitHub style)
```python
def parse_next_link(response):
    link = response.headers.get("Link", "")
    for part in link.split(","):
        if 'rel="next"' in part:
            return part.split(";")[0].strip(" <>")
    return None
```

Always cap the number of pages when exploring. An unbounded loop can hammer an API and your quota.

---

## 5. Retries and backoff
Transient failures (429, 500, 502, 503, 504) are common. Retry with exponential backoff.

```python
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

session = requests.Session()

retry_strategy = Retry(
    total=5,
    backoff_factor=0.5,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"],
    respect_retry_after_header=True,
)

adapter = HTTPAdapter(max_retries=retry_strategy)
session.mount("https://", adapter)
session.mount("http://", adapter)

try:
    response = session.get(url, timeout=10)
    print(response.status_code)
except requests.RequestException as exc:
    print(f"Request failed after retries: {exc}")
```

`Retry-After` headers are respected. For non-idempotent methods (POST), be careful: retrying can duplicate records.

### Rate limits
```python
def remaining_quota(response):
    remaining = response.headers.get("X-RateLimit-Remaining")
    reset = response.headers.get("X-RateLimit-Reset")
    return remaining, reset

try:
    response = requests.get("https://api.github.com/rate_limit", timeout=10)
    print(remaining_quota(response))
except requests.RequestException as exc:
    print(f"Rate-limit check failed: {exc}")
```

If you hit a limit, wait until the reset time instead of retrying immediately. Cache responses where possible.

---

## 6. Turning JSON into data
### A single object
```python
import pandas as pd

json_data = {
    "id": 1,
    "name": "example",
    "tags": ["a", "b"],
}

df = pd.DataFrame([json_data])
print(df)
```

### A list of objects
```python
records = [
    {"id": 1, "name": "alpha", "value": 10.5},
    {"id": 2, "name": "beta", "value": 20.3},
    {"id": 3, "name": "gamma", "value": 15.8},
]

df_records = pd.DataFrame(records)
print(df_records)
```

### Nested JSON
`pd.json_normalize()` flattens nested dictionaries into columns.

```python
nested = [
    {"id": 1, "customer": {"name": "Alice", "country": "US"}, "total": 100},
    {"id": 2, "customer": {"name": "Bob", "country": "CA"}, "total": 200},
]

flat = pd.json_normalize(nested)
print(flat)

# Keep a nested list as a column instead of exploding it
flat_lists = pd.json_normalize(nested, max_level=0)
print(flat_lists)
```

For deeply nested data, normalize one level at a time and join on IDs.

### Polars and PyArrow
```python
import polars as pl
import pyarrow as pa

df_pl = pl.from_pandas(flat)
df_arrow = pa.Table.from_pandas(flat, preserve_index=False)

print(df_pl)
print(df_arrow.schema)
```

If the API returns newline-delimited JSON (NDJSON), use `pl.read_ndjson()` or `pd.read_json(..., lines=True)`.

---

## 7. Microsoft Fabric and enterprise APIs
### Fabric REST API
Fabric exposes REST endpoints for workspaces, items, jobs, and more. Authenticate with an Azure AD token.

```python
import os

fabric_token = os.getenv("FABRIC_TOKEN")
headers = {"Authorization": f"Bearer {fabric_token}"} if fabric_token else {}

try:
    response = requests.get(
        "https://api.fabric.microsoft.com/v1/workspaces",
        headers=headers,
        timeout=10,
    )
    print("Status:", response.status_code)
    if response.ok:
        workspaces = response.json().get("value", [])
        print("Workspaces:", [w["displayName"] for w in workspaces[:5]])
except requests.RequestException as exc:
    print(f"Fabric request failed: {exc}")
```

### Secrets in a Fabric notebook
```python
try:
    import notebookutils
    secret = notebookutils.credentials.getSecret(
        "https://my-key-vault.vault.azure.net/",
        "my-api-key",
    )
    print("Secret retrieved:", secret is not None)
except Exception as exc:
    print(f"notebookutils is only available in Fabric: {exc}")
```

### Microsoft Graph / Azure DevOps
The pattern is identical: obtain a token, send it in the `Authorization` header, paginate, and handle throttling. Use the official SDKs when they exist:

```bash
uv add msgraph-sdk azure-identity
```

---

## 8. R (httr2) → Requests map
| Task | R (httr2) | Python (Requests) |
| --- | --- | --- |
| Create request | `request(url)` | `requests.get(url)` |
| Add query | `req_url_query(q = ...)` | `params={...}` |
| Add headers | `req_headers(...)` | `headers={...}` |
| Auth | `req_auth_bearer_token(...)` | `headers={"Authorization": ...}` |
| Perform | `req_perform()` | `response = requests.get(...)` |
| Check status | `resp_check_status()` | `response.raise_for_status()` |
| Parse JSON | `resp_body_json()` | `response.json()` |
| Retry | `req_retry()` | `HTTPAdapter` + `Retry` |
| Timeout | `req_timeout()` | `timeout=` |

---

## 9. Reproducibility and ethics
- **Cache** responses during development so you do not repeatedly hit the API.
- **Record** the request URL, parameters, and response timestamp.
- **Respect** terms of service, robots.txt, and rate limits.
- **Do not** scrape personal data without authorization.
- **Do not** bypass authentication or paywalls.
- **Use** the smallest scope and the shortest-lived token possible.
- **Handle** API changes gracefully: validate the schema before using it.

```python
from datetime import datetime, timezone

metadata = {
    "url": url,
    "fetched_at": datetime.now(timezone.utc).isoformat(),
    "status": getattr(response, "status_code", None),
}
print(metadata)
```

---

## 🏆 Challenge Exercise: The Weather Reporter
1. Find a free public API such as **Open-Meteo** (no key required).
2. Write a script to get the current temperature for your city.
3. Parse the JSON response and print: `"The current temperature in [City] is [Temp]°C."`
4. Add a timeout and `raise_for_status()`.
5. **Bonus:** Get the 7-day forecast and load it into a pandas DataFrame.
6. **Bonus:** Convert the DataFrame to Polars and PyArrow.
7. **Fabric bonus:** store the API key in Key Vault, read it with `notebookutils.credentials.getSecret`, and write the forecast to a Delta table.

---

<!-- footer-nav:start -->
[⬅️ Previous: Databases & SQL endpoints](02_databases.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Local user interfaces ➡️](04_local_ui.md)
<!-- footer-nav:end -->
