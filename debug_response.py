#!/usr/bin/env python3
"""
Debug script to inspect raw API response
"""
import os
import sys
import json
import requests

api_key = os.environ.get("REVEYES_API_KEY")
if not api_key:
    print("Error: REVEYES_API_KEY not set")
    sys.exit(1)

task_id = sys.argv[1] if len(sys.argv) > 1 else None
if not task_id:
    print("Usage: python debug_response.py <task_id>")
    sys.exit(1)

url = f"https://server.reveyes.cn/api/open/v1/reviews/result/{task_id}"
headers = {"X-API-Key": api_key}

resp = requests.get(url, headers=headers, params={"page": 1, "page_size": 10})
print(f"Status: {resp.status_code}")
print(f"\nRaw Response:\n{json.dumps(resp.json(), indent=2, ensure_ascii=False)}")

body = resp.json()
if body.get("code") == 0:
    data = body.get("data", {})
    print(f"\n=== data keys: {list(data.keys())}")
    if "reviews" in data:
        print(f"=== reviews keys: {list(data['reviews'].keys())}")
        print(f"=== reviews.total: {data['reviews'].get('total')}")
        print(f"=== reviews.data length: {len(data['reviews'].get('data', []))}")
    else:
        print("⚠️  'reviews' key NOT found in data!")
        print(f"Available keys: {list(data.keys())}")
