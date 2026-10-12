#!/usr/bin/env python3
"""Read-only public frontend/API connectivity check; NEVER tests money, identity or permissions.

Usage: python scripts/verify_public_release.py --base-url https://your-verified-domain
No credentials, private internal URLs, log dumps or PII are printed.
"""
import argparse
import json
import sys
from urllib.parse import urlsplit, urlunsplit
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


def base_https(value: str, allow_http_local: bool = False) -> str:
    parsed = urlsplit(value.strip().rstrip('/'))
    secure = parsed.scheme == 'https'
    local = parsed.scheme == 'http' and parsed.hostname in {'127.0.0.1', 'localhost'}
    if not (secure or (allow_http_local and local)) or parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path not in ('', '/'):
        raise ValueError('Use an HTTPS origin only, or localhost HTTP with --allow-localhost. No path, secrets or query parameters.')
    return urlunsplit((parsed.scheme, parsed.netloc, '', '', ''))


def get(url: str, timeout: float = 12.0):
    req = Request(url, headers={'Accept': 'application/json,text/html;q=0.9', 'User-Agent': 'TradePool-public-release-readonly/1.0'})
    with urlopen(req, timeout=timeout) as r:
        body = r.read(16384)
        return r.status, r.headers, body


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', required=True, help='Actual public HTTPS frontend origin')
    parser.add_argument('--allow-localhost', action='store_true', help='Allow http://localhost or http://127.0.0.1 for local testing only')
    args = parser.parse_args(argv)
    try:
        origin = base_https(args.base_url, args.allow_localhost)
        print('Public origin:', origin)
        page_status, page_headers, page_body = get(origin + '/')
        print('Homepage HTTP:', page_status)
        health_status, health_headers, health_body = get(origin + '/api/health/full')
        result = json.loads(health_body)
        frontend = result.get('frontend')
        backend = result.get('backend')
        database = result.get('database')
        print('Health HTTP:', health_status)
        print('Frontend:', frontend, '| Backend:', backend, '| Database:', database)
        print('Financial integration status:', result.get('financial_integrations', 'unknown'))
        if page_status != 200 or health_status != 200:
            raise RuntimeError('Public site or health endpoint returned non-200')
        if not (frontend == 'ready' and backend == 'ready' and database == 'reachable'):
            raise RuntimeError('All three components must report ready/reachable')
        if b'<html' not in page_body.lower() and b'<!doctype' not in page_body.lower():
            print('NOTE: Homepage was HTTP 200 but did not contain an HTML marker in sampled bytes.')
        print('PASS: basic public app connectivity only. Security/AI/payments/trading not certified.')
        return 0
    except (ValueError, URLError, HTTPError, OSError, RuntimeError, json.JSONDecodeError) as exc:
        print('FAIL:', type(exc).__name__, str(exc)[:320], file=sys.stderr)
        print('No data was changed. Inspect Railway frontend/backend logs.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
