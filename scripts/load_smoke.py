"""Bounded local API load and concurrent read-smoke test.
Use ONLY on development/staging; remote hosts require explicit --allow-remote.
Not an audited performance or banking concurrency benchmark.
"""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor,as_completed
from statistics import median
from time import monotonic
from urllib.parse import urlparse
from urllib.request import urlopen

ENDPOINTS=['/health/ready','/api/catalogue','/api/pools']

def fetch(base:str,n:int,timeout:float):
    url=base+ENDPOINTS[n%len(ENDPOINTS)]
    start=monotonic()
    try:
        with urlopen(url,timeout=timeout) as res:
            res.read(150)
            return (res.status,monotonic()-start)
    except Exception:
        return (0,monotonic()-start)

def main():
    a=argparse.ArgumentParser()
    a.add_argument('--base',default='http://localhost:8000')
    a.add_argument('--requests',type=int,default=150)
    a.add_argument('--workers',type=int,default=10)
    a.add_argument('--timeout',type=float,default=8)
    a.add_argument('--allow-remote',action='store_true')
    o=a.parse_args()
    base=o.base.rstrip('/')
    if not o.allow_remote and urlparse(base).hostname not in ('localhost','127.0.0.1','::1'):
        a.error('Remote load testing is disabled by default; use a permitted staging environment and --allow-remote')
    if not (1<=o.requests<=2000 and 1<=o.workers<=30):
        a.error('Keep requests between 1-2000 and workers between 1-30')
    print(f'Testing {base}: {o.requests} requests / {o.workers} workers, read-only endpoints only')
    started=monotonic()
    with ThreadPoolExecutor(max_workers=o.workers) as pool:
        futures=[pool.submit(fetch,base,n,o.timeout) for n in range(o.requests)]
        results=[f.result() for f in as_completed(futures)]
    elapsed=monotonic()-started
    times=sorted(r[1]*1000 for r in results)
    failed=sum(1 for status,_ in results if status!=200)
    p95=times[min(len(times)-1,int(.95*(len(times)-1)))]
    print(f'Elapsed: {elapsed:.2f}s; throughput: {o.requests/max(elapsed,.01):.1f} requests/s; failures: {failed}')
    print(f'Latency ms: median {median(times):.1f}; p95 {p95:.1f}; worst {times[-1]:.1f}')
    return 1 if failed else 0

if __name__=='__main__':raise SystemExit(main())
