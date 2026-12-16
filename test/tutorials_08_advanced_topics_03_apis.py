"""Auto-generated from tutorials/08_advanced_topics/03_apis.md. Do not edit by hand."""

# Source: tutorials/08_advanced_topics/03_apis.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 29
    (29, 'import requests\n\nurl = "https://api.github.com/repos/psf/requests"\nresponse = None\n\ntry:\n    response = requests.get(url, timeout=10)\n    response.raise_for_status()\n    data = response.json()\n    print(f"Repository: {data[\'name\']}")\n    print(f"Stars: {data[\'stargazers_count\']:,}")\nexcept requests.RequestException as exc:\n    print(f"Request failed: {exc}")\n    data = {"name": "requests", "stargazers_count": 0}'),
    # Block at source line 49
    (49, 'response = requests.get(url, timeout=(5, 30))'),
    # Block at source line 56
    (56, 'if response.status_code == 200:\n    payload = response.json()\nelse:\n    print("Status:", response.status_code)\n    print("Body:", response.text[:500])'),
    # Block at source line 67
    (67, 'params = {\n    "q": "python data analysis",\n    "sort": "stars",\n    "order": "desc",\n    "per_page": 5,\n}\n\nheaders = {\n    "Accept": "application/vnd.github+json",\n    "User-Agent": "python-tutorial",\n}\n\ntry:\n    response = requests.get(\n        "https://api.github.com/search/repositories",\n        params=params,\n        headers=headers,\n        timeout=10,\n    )\n    response.raise_for_status()\n    results = response.json().get("items", [])\n    print("Returned:", len(results))\n    for item in results[:3]:\n        print(item["full_name"], item["stargazers_count"])\nexcept requests.RequestException as exc:\n    print(f"Search request failed: {exc}")\n    results = []'),
    # Block at source line 103
    (103, 'import os\n\ntoken = os.getenv("GITHUB_TOKEN")\n\nheaders = {"Authorization": f"Bearer {token}"} if token else {}\n\ntry:\n    response = requests.get(\n        "https://api.github.com/user",\n        headers=headers,\n        timeout=10,\n    )\n    print("Status:", response.status_code)\nexcept requests.RequestException as exc:\n    print(f"Auth request failed: {exc}")'),
    # Block at source line 122
    (122, 'api_key = os.getenv("MY_API_KEY")\nheaders = {"X-API-Key": api_key} if api_key else {}'),
    # Block at source line 128
    (128, 'from requests.auth import HTTPBasicAuth\n\nauth = HTTPBasicAuth("username", os.getenv("API_PASSWORD", ""))'),
    # Block at source line 147
    (147, 'def fetch_pages(base_url, max_pages=3, page_size=100):\n    rows = []\n    for page in range(1, max_pages + 1):\n        try:\n            response = requests.get(\n                base_url,\n                params={"page": page, "per_page": page_size},\n                timeout=10,\n            )\n            response.raise_for_status()\n            batch = response.json()\n        except requests.RequestException as exc:\n            print(f"Stopped at page {page}: {exc}")\n            break\n\n        if not batch:\n            break\n        rows.extend(batch)\n    return rows\n\n# Example shape; not executed against a live endpoint.\n# rows = fetch_pages("https://api.example.com/items")'),
    # Block at source line 173
    (173, 'def fetch_cursor(url, max_pages=3):\n    rows = []\n    current = url\n\n    for _ in range(max_pages):\n        if not current:\n            break\n        try:\n            response = requests.get(current, timeout=10)\n            response.raise_for_status()\n            payload = response.json()\n        except requests.RequestException as exc:\n            print(f"Stopped: {exc}")\n            break\n\n        rows.extend(payload.get("data", []))\n        current = payload.get("next")\n\n    return rows'),
    # Block at source line 196
    (196, 'def parse_next_link(response):\n    link = response.headers.get("Link", "")\n    for part in link.split(","):\n        if \'rel="next"\' in part:\n            return part.split(";")[0].strip(" <>")\n    return None'),
    # Block at source line 212
    (212, 'from requests.adapters import HTTPAdapter\nfrom urllib3.util.retry import Retry\n\nsession = requests.Session()\n\nretry_strategy = Retry(\n    total=5,\n    backoff_factor=0.5,\n    status_forcelist=[429, 500, 502, 503, 504],\n    allowed_methods=["GET"],\n    respect_retry_after_header=True,\n)\n\nadapter = HTTPAdapter(max_retries=retry_strategy)\nsession.mount("https://", adapter)\nsession.mount("http://", adapter)\n\ntry:\n    response = session.get(url, timeout=10)\n    print(response.status_code)\nexcept requests.RequestException as exc:\n    print(f"Request failed after retries: {exc}")'),
    # Block at source line 240
    (240, 'def remaining_quota(response):\n    remaining = response.headers.get("X-RateLimit-Remaining")\n    reset = response.headers.get("X-RateLimit-Reset")\n    return remaining, reset\n\ntry:\n    response = requests.get("https://api.github.com/rate_limit", timeout=10)\n    print(remaining_quota(response))\nexcept requests.RequestException as exc:\n    print(f"Rate-limit check failed: {exc}")'),
    # Block at source line 259
    (259, 'import pandas as pd\n\njson_data = {\n    "id": 1,\n    "name": "example",\n    "tags": ["a", "b"],\n}\n\ndf = pd.DataFrame([json_data])\nprint(df)'),
    # Block at source line 273
    (273, 'records = [\n    {"id": 1, "name": "alpha", "value": 10.5},\n    {"id": 2, "name": "beta", "value": 20.3},\n    {"id": 3, "name": "gamma", "value": 15.8},\n]\n\ndf_records = pd.DataFrame(records)\nprint(df_records)'),
    # Block at source line 287
    (287, 'nested = [\n    {"id": 1, "customer": {"name": "Alice", "country": "US"}, "total": 100},\n    {"id": 2, "customer": {"name": "Bob", "country": "CA"}, "total": 200},\n]\n\nflat = pd.json_normalize(nested)\nprint(flat)\n\n# Keep a nested list as a column instead of exploding it\nflat_lists = pd.json_normalize(nested, max_level=0)\nprint(flat_lists)'),
    # Block at source line 304
    (304, 'import polars as pl\nimport pyarrow as pa\n\ndf_pl = pl.from_pandas(flat)\ndf_arrow = pa.Table.from_pandas(flat, preserve_index=False)\n\nprint(df_pl)\nprint(df_arrow.schema)'),
    # Block at source line 323
    (323, 'import os\n\nfabric_token = os.getenv("FABRIC_TOKEN")\nheaders = {"Authorization": f"Bearer {fabric_token}"} if fabric_token else {}\n\ntry:\n    response = requests.get(\n        "https://api.fabric.microsoft.com/v1/workspaces",\n        headers=headers,\n        timeout=10,\n    )\n    print("Status:", response.status_code)\n    if response.ok:\n        workspaces = response.json().get("value", [])\n        print("Workspaces:", [w["displayName"] for w in workspaces[:5]])\nexcept requests.RequestException as exc:\n    print(f"Fabric request failed: {exc}")'),
    # Block at source line 344
    (344, 'try:\n    import notebookutils\n    secret = notebookutils.credentials.getSecret(\n        "https://my-key-vault.vault.azure.net/",\n        "my-api-key",\n    )\n    print("Secret retrieved:", secret is not None)\nexcept Exception as exc:\n    print(f"notebookutils is only available in Fabric: {exc}")'),
    # Block at source line 389
    (389, 'from datetime import datetime, timezone\n\nmetadata = {\n    "url": url,\n    "fetched_at": datetime.now(timezone.utc).isoformat(),\n    "status": getattr(response, "status_code", None),\n}\nprint(metadata)'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
