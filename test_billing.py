#!/usr/bin/env python3
"""
Novita Billing API Test Script
Tests balance and usage endpoints to diagnose issues.
"""

import os
import time
import json
import requests

API_KEY = os.environ.get("NOVITA_API_KEY", "")
BASE_URL = "https://api.novita.ai"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

def test_endpoint(name, method, path, params=None):
    url = f"{BASE_URL}{path}"
    print(f"\n{'='*60}")
    print(f"TEST: {name}")
    print(f"URL:  {method} {url}")
    if params:
        print(f"Params: {params}")
    
    try:
        resp = requests.request(method, url, headers=headers, params=params, timeout=10)
        print(f"HTTP: {resp.status_code}")
        try:
            data = resp.json()
            print(f"Body: {json.dumps(data, indent=2)}")
        except Exception:
            print(f"Body: {resp.text[:500]}")
    except Exception as e:
        print(f"Error: {e}")

def main():
    print(f"Testing Novita Billing API")
    print(f"Key: {API_KEY[:10]}...{API_KEY[-4:]}")
    
    # 1. Balance endpoint (documented as /v3/user/balance)
    test_endpoint("User Balance", "GET", "/v3/user/balance")
    
    # 2. LLM usage - last 30 days by day
    now = int(time.time())
    start = now - (30 * 86400)
    test_endpoint(
        "LLM Usage (30d, daily)",
        "GET",
        "/v3/billing/usage-based",
        params={
            "cycleType": "Day",
            "productCategory": "llm",
            "startTime": str(start),
            "endTime": str(now),
        }
    )
    
    # 3. Sandbox usage
    test_endpoint(
        "Sandbox Usage (30d, daily)",
        "GET",
        "/v3/billing/usage-based",
        params={
            "cycleType": "Day",
            "productCategory": "summary",
            "startTime": str(start),
            "endTime": str(now),
        }
    )
    
    # 4. Monthly bill
    test_endpoint("Monthly Bill", "GET", "/v3/billing/monthly-bill")
    
    # 5. Verify key works for LLM
    print(f"\n{'='*60}")
    print("TEST: LLM Key Validation")
    resp = requests.post(
        f"{BASE_URL}/openai/v1/chat/completions",
        headers=headers,
        json={
            "model": "meta-llama/llama-3.1-8b-instruct",
            "messages": [{"role": "user", "content": "hi"}],
            "max_tokens": 5,
        },
        timeout=15,
    )
    print(f"HTTP: {resp.status_code}")
    if resp.status_code == 200:
        data = resp.json()
        print(f"LLM response: {data['choices'][0]['message']['content']}")
        print("✅ API key is valid for LLM inference")
    else:
        print(f"Body: {resp.text[:300]}")
        print("❌ API key failed for LLM inference")

if __name__ == "__main__":
    main()
