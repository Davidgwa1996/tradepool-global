"""Opt-in local Docker end-to-end API integration check using REAL PostgreSQL.
Creates one disposable test account + pending pool + trade request; never processes money.
Run ONLY after starting the local Compose services with --allow-local-writes.
"""
import argparse
import json
import uuid
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from urllib.parse import urlparse

def call(base,method,path,body=None,token=None):
    headers={'Accept':'application/json'}
    if body is not None:headers['Content-Type']='application/json'
    if token:headers['Authorization']='Bearer '+token
    req=Request(base+path,method=method,headers=headers,data=json.dumps(body).encode() if body is not None else None)
    try:
        with urlopen(req,timeout=15) as r:
            content=r.read(2_000_000)
            return r.status,json.loads(content) if content else {}
    except HTTPError as exc:
        return exc.code,{'error':exc.read(400).decode(errors='replace')}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--base',default='http://localhost:8000')
    ap.add_argument('--allow-local-writes',action='store_true')
    o=ap.parse_args()
    base=o.base.rstrip('/')
    if urlparse(base).hostname not in ('localhost','127.0.0.1') or not o.allow_local_writes:
        ap.error('Only local API is allowed, and --allow-local-writes must be supplied')
    email='qa-'+uuid.uuid4().hex[:12]+'@example.test'
    pwd=uuid.uuid4().hex+'-qa-pass!'
    status,account=call(base,'POST','/api/auth/signup',{
        'email':email,'password':pwd,'display_name':'Local QA Tester',
        'business_name':'TradePool Local QA Business','business_type':'Trader','home_city':'Nairobi'})
    assert status==201,(status,account)
    token=account['session_token']
    status,me=call(base,'GET','/api/auth/me',token=token)
    assert status==200 and me['email']==email,(status,me)
    status,pool=call(base,'POST','/api/pools',{
        'route':'Import','category_slug':'electronics-ict','product_slug':'phone-accessories',
        'destination':'Nairobi','target_kes':2_000_000,'minimum_kes':200_000},token)
    assert status==201 and pool['status']=='PENDING_REVIEW',(status,pool)
    status,mine=call(base,'GET','/api/pools/mine',token=token)
    assert status==200 and any(x['reference']==pool['reference'] for x in mine)
    status,public=call(base,'GET','/api/pools')
    assert status==200 and all(x['reference']!=pool['reference'] for x in public), 'Pending pool became public'
    status,request=call(base,'POST','/api/trade-interests',{
        'route':'Import','category_slug':'electronics-ict','product_slug':'phone-accessories',
        'funding_mode':'self','total_budget_kes':200_000,'self_funds_kes':200_000,
        'destination':'Nairobi'},token)
    assert status==201,(status,request)
    status,matches=call(base,'GET',f"/api/trade-interests/{request['reference']}/matches",token=token)
    assert status==200 and matches['next_action'] in ('CREATE_POOL','SELECT_OPEN_POOL'),(status,matches)
    status,logout=call(base,'POST','/api/auth/logout',{},token)
    assert status==200
    status,_=call(base,'GET','/api/auth/me',token=token)
    assert status==401
    print('PASS: Real local API ↔ configured database signup, session, private pool, matching, trade request and logout')
    print('Test records retained for audit (no real money):',pool['reference'],request['reference'])
    return 0

if __name__=='__main__':raise SystemExit(main())
