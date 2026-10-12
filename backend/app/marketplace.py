"""Account and non-financial procurement APIs; pending-review safeguards."""
from datetime import datetime, timedelta, timezone
import hashlib
import os
import re
import secrets
import uuid
from argon2 import PasswordHasher, exceptions as argon_errors
from fastapi import APIRouter, Depends, Header, HTTPException, Request, UploadFile, File
from pydantic import BaseModel, Field
from fastapi.responses import Response
from PIL import Image, UnidentifiedImageError
from io import BytesIO
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .db import get_db
from .models import Account, AuthSession, TradeInterest, TradePool, PoolMembership, Category, Product, AuthAttempt, AuditEvent, Notification, MediaAsset, SiteSection

router = APIRouter(prefix='/api')
hasher = PasswordHasher(time_cost=2,memory_cost=32768,parallelism=2)
AUTH_DAYS=7
EMAIL_RE=re.compile(r'^[^\s@]+@[^\s@]+\.[^\s@]+$')
ROUTES={'Import','Buy Local','Export','Supply','Contract'}
FUNDING={'self','partial','bank'}

def ref(prefix): return prefix+'-'+uuid.uuid4().hex[:10].upper()
def checksum(token): return hashlib.sha256(token.encode()).hexdigest()
def check_category(db,category,product,other):
    cat=db.scalar(select(Category).where(Category.slug==category))
    if cat is None: raise HTTPException(422, 'Unknown category')
    product_found=db.scalar(select(Product.id).where(Product.category_id==cat.id,Product.slug==product))
    if product_found is None: raise HTTPException(422,'Choose a catalogue product')
    if category=='other-not-listed' and len(other.strip())<10:
        raise HTTPException(422,'Other requires a description of at least 10 characters')

def require_account(authorization:str|None=Header(default=None),db:Session=Depends(get_db)):
    if not authorization or not authorization.startswith('Bearer '): raise HTTPException(401,'Sign in first')
    token=authorization[7:]
    if not (20<len(token)<180): raise HTTPException(401,'Invalid session')
    result=db.execute(select(Account).join(AuthSession,Account.id==AuthSession.account_id).where(
        AuthSession.token_hash==checksum(token),AuthSession.expires_at>datetime.now(timezone.utc))).scalar_one_or_none()
    if result is None or result.status!='ACTIVE': raise HTTPException(401,'Session expired or account closed. Sign in again')
    return result

def account_info(a):
    return {'id':a.id,'email':a.email,'display_name':a.display_name,'business_name':a.business_name,
            'business_type':a.business_type,'home_city':a.home_city,'verification':a.verification,'role':a.role,'status':a.status}

def session_for(db,a):
    token=secrets.token_urlsafe(40)
    db.add(AuthSession(account_id=a.id,token_hash=checksum(token),expires_at=datetime.now(timezone.utc)+timedelta(days=AUTH_DAYS)))
    db.commit()
    return {'account':account_info(a),'session_token':token}

def throttle(db:Session, action:str, identifier:str, limit:int, minutes:int):
    """Simple shared-DB limiter; production ingress must also have distributed IP throttling."""
    hashed=hashlib.sha256((os.getenv('RATE_LIMIT_PEPPER','tradepool-local-demo')+':'+identifier.lower().strip()).encode()).hexdigest()
    cutoff=datetime.now(timezone.utc)-timedelta(minutes=minutes)
    attempts=db.scalar(select(func.count(AuthAttempt.id)).where(
        AuthAttempt.scope==action,AuthAttempt.identifier_hash==hashed,AuthAttempt.created_at>cutoff)) or 0
    if attempts>=limit: raise HTTPException(429,'Too many attempts. Try again later.')
    db.add(AuthAttempt(scope=action,identifier_hash=hashed))
    db.commit()

def audit(db:Session, actor:int|None, action:str, target:str):
    db.add(AuditEvent(actor_id=actor,action=action,target=target))

def notice(db:Session, a:int, title:str, body:str):
    db.add(Notification(account_id=a,title=title,message=body))

def verify_password(hash_:str,plain:str):
    try:return bool(hasher.verify(hash_,plain))
    except (argon_errors.VerifyMismatchError,argon_errors.VerificationError,argon_errors.InvalidHashError):return False

class Registration(BaseModel):
    email:str=Field(min_length=6,max_length=240)
    password:str=Field(min_length=12,max_length=128)
    display_name:str=Field(min_length=2,max_length=120)
    business_name:str=Field(min_length=2,max_length=180)
    business_type:str=Field(default='Trader',max_length=50)
    home_city:str=Field(default='Nairobi',max_length=100)

class Login(BaseModel):
    email:str
    password:str

@router.post('/auth/signup',status_code=201)
def signup(req:Registration,db:Session=Depends(get_db)):
    if os.getenv('ALLOW_BETA_SIGNUPS','false').lower() != 'true': raise HTTPException(403,'Registration is not open in this environment')
    email=req.email.strip().lower()
    throttle(db,'signup',email,3,60)
    if not EMAIL_RE.fullmatch(email): raise HTTPException(422,'Enter a valid email address')
    if len(req.password.encode('utf-8'))>256: raise HTTPException(422,'Password too long')
    if db.scalar(select(Account.id).where(Account.email==email)):
        raise HTTPException(409,'Email already registered')
    a=Account(email=email,password_hash=hasher.hash(req.password),display_name=req.display_name.strip(),
        business_name=req.business_name.strip(),business_type=req.business_type,home_city=req.home_city)
    db.add(a)
    try: db.commit()
    except IntegrityError:
        db.rollback();raise HTTPException(409,'Email already registered')
    db.refresh(a)
    audit(db,a.id,'account_created',str(a.id));db.commit()
    return session_for(db,a)

@router.post('/auth/login')
def login(req:Login,db:Session=Depends(get_db)):
    throttle(db,'login',req.email,8,15)
    a=db.scalar(select(Account).where(Account.email==req.email.strip().lower(),Account.status=='ACTIVE'))
    if a is None:
        try: hasher.verify(hasher.hash('dummy password never used'),req.password)
        except Exception: pass
        raise HTTPException(401,'Invalid email or password')
    if not verify_password(a.password_hash,req.password):
        raise HTTPException(401,'Invalid email or password')
    return session_for(db,a)

@router.get('/auth/me')
def me(account:Account=Depends(require_account)):
    return account_info(account)

class ProfileUpdate(BaseModel):
    display_name:str=Field(min_length=2,max_length=120)
    business_name:str=Field(min_length=2,max_length=180)
    business_type:str=Field(min_length=2,max_length=50)
    home_city:str=Field(min_length=2,max_length=100)

@router.patch('/auth/profile')
def update_profile(req:ProfileUpdate,account:Account=Depends(require_account),db:Session=Depends(get_db)):
    values={k:v.strip() for k,v in req.model_dump().items()}
    if any(not v for v in values.values()): raise HTTPException(422,'Fields cannot be blank')
    if account.business_name!=values['business_name'] or account.business_type!=values['business_type']:
        account.verification='UNVERIFIED'  # business identity changes need a new review
    for key,value in values.items(): setattr(account,key,value)
    account.updated_at=datetime.now(timezone.utc)
    audit(db,account.id,'profile_updated',str(account.id))
    notice(db,account.id,'Profile updated','Your profile information was saved. Any business identity changes require a new review.')
    db.commit();return account_info(account)

class CloseIn(BaseModel):
    password:str
    confirmation:str

@router.post('/auth/close-account')
def close_account(req:CloseIn,account:Account=Depends(require_account),db:Session=Depends(get_db)):
    if req.confirmation!='CLOSE MY ACCOUNT':raise HTTPException(422,'Enter CLOSE MY ACCOUNT to confirm')
    if account.role=='owner':raise HTTPException(409,'Transfer platform ownership through an approved operator process before closing the owner account')
    if not verify_password(account.password_hash,req.password):raise HTTPException(403,'Password confirmation failed')
    approved=db.scalar(select(func.count(TradePool.id)).where(
       TradePool.creator_id==account.id,TradePool.status.in_(['APPROVED_OPEN','APPROVED_FULL']))) or 0
    active=db.scalar(select(func.count(PoolMembership.id)).where(
       PoolMembership.account_id==account.id,PoolMembership.status=='PENDING_ELIGIBILITY')) or 0
    if approved or active:raise HTTPException(409,'Withdraw active pool applications and contact support about approved pools before closing your account')
    for pool in db.scalars(select(TradePool).where(TradePool.creator_id==account.id,TradePool.status=='PENDING_REVIEW')):
        pool.status='CANCELLED_BY_CREATOR'
    account.status='CLOSED'
    account.closed_at=datetime.now(timezone.utc)
    db.query(AuthSession).filter(AuthSession.account_id==account.id).delete(synchronize_session=False)
    audit(db,account.id,'account_closed',str(account.id))
    db.commit()
    return {'closed':True,'message':'Account closed, sessions revoked. Limited records may be retained for security and legal obligations. Contact privacy support for data rights.'}

@router.get('/notifications/mine')
def notifications(account:Account=Depends(require_account),db:Session=Depends(get_db)):
    records=db.scalars(select(Notification).where(Notification.account_id==account.id).order_by(Notification.id.desc()).limit(60)).all()
    return [{'id':r.id,'title':r.title,'message':r.message,'read':r.read,'created_at':r.created_at.isoformat()} for r in records]

@router.post('/notifications/{notification_id}/read')
def read_notification(notification_id:int,account:Account=Depends(require_account),db:Session=Depends(get_db)):
    item=db.scalar(select(Notification).where(Notification.id==notification_id,Notification.account_id==account.id))
    if item is None:raise HTTPException(404,'Notification unavailable')
    item.read=True;db.commit();return {'read':True}

@router.post('/auth/logout')
def logout(authorization:str|None=Header(default=None),db:Session=Depends(get_db)):
    if authorization and authorization.startswith('Bearer '):
        session=db.scalar(select(AuthSession).where(AuthSession.token_hash==checksum(authorization[7:])))
        if session: db.delete(session);db.commit()
    return {'logged_out':True}

# Structured geographic choices are not live freight or customs confirmations.
ALLOWED_MODES={'Sea','Air','Road'}
COUNTRIES={'China','India','United Arab Emirates','Turkey','Japan','United Kingdom','United States','Saudi Arabia','South Africa','Egypt','Germany','Netherlands','Vietnam','Malaysia','South Korea','Thailand','Indonesia','Pakistan','Uganda','Tanzania','Rwanda','Ethiopia','Singapore','France','Italy','Belgium','Australia','Other — specify during verification'}
KENYA_GATEWAYS={
'Sea':{'Port of Mombasa','Port of Lamu'},
'Air':{'JKIA — Nairobi','Moi International Airport — Mombasa','Eldoret International Airport'},
'Road':{'Malaba border','Busia border','Namanga border','Moyale border','Taveta border','Lunga Lunga border','Isebania border'}}

def check_route_details(route:str,details:dict):
    if not details:return  # backward-compatible legacy requests without structured routing
    required={'origin_country','origin_place','destination_country','destination_terminal','mode','delivery_city'}
    if not required.issubset(details) or any(not isinstance(details[k],str) or not 0<len(details[k])<=100 for k in required):raise HTTPException(422,'Incomplete or invalid trade routing')
    if route in ('Import','Export'):
        if details['mode'] not in ALLOWED_MODES:raise HTTPException(422,'Invalid transport mode')
        corridor_country=details['origin_country'] if route=='Import' else details['destination_country']
        if details['mode']=='Road' and corridor_country not in {'Uganda','Tanzania','Rwanda','Ethiopia'}:raise HTTPException(422,'Road trade from this country is not supported in the Kenya pilot')
        if route=='Import':
            if details['destination_country']!='Kenya' or details['origin_country'] not in COUNTRIES or details['destination_terminal'] not in KENYA_GATEWAYS[details['mode']]:raise HTTPException(422,'Invalid Kenya import route')
        else:
            if details['origin_country']!='Kenya' or details['destination_country'] not in COUNTRIES or details['origin_place'] not in KENYA_GATEWAYS[details['mode']]:raise HTTPException(422,'Invalid Kenya export route')

class InterestIn(BaseModel):
    route:str
    category_slug:str
    product_slug:str
    other_description:str=Field(default='',max_length=500)
    funding_mode:str
    total_budget_kes:int=Field(ge=1,le=1_000_000_000)
    self_funds_kes:int=Field(ge=0,le=1_000_000_000)
    destination:str=Field(min_length=2,max_length=100)
    route_details:dict[str,str]=Field(default_factory=dict)

@router.post('/trade-interests',status_code=201)
def interest(req:InterestIn,account:Account=Depends(require_account),db:Session=Depends(get_db)):
    if req.route not in ROUTES or req.funding_mode not in FUNDING: raise HTTPException(422,'Invalid trade route or funding')
    if req.self_funds_kes>req.total_budget_kes or (req.funding_mode=='self' and req.total_budget_kes!=req.self_funds_kes) or (req.funding_mode=='bank' and req.self_funds_kes!=0):
        raise HTTPException(422,'Funding amounts do not agree with financing choice')
    check_category(db,req.category_slug,req.product_slug,req.other_description)
    check_route_details(req.route,req.route_details)
    row=TradeInterest(owner_id=account.id,reference=ref('REQ'),**req.model_dump())
    db.add(row);db.commit();db.refresh(row)
    return {'reference':row.reference,'status':row.status,'message':'Saved privately for eligibility review. This is not a bank approval.'}

@router.get('/trade-interests/mine')
def mine(account:Account=Depends(require_account),db:Session=Depends(get_db)):
    rows=db.scalars(select(TradeInterest).where(TradeInterest.owner_id==account.id).order_by(TradeInterest.id.desc())).all()
    return [{'reference':r.reference,'route':r.route,'category_slug':r.category_slug,'product_slug':r.product_slug,
            'funding_mode':r.funding_mode,'total_budget_kes':r.total_budget_kes,'destination':r.destination,'route_details':r.route_details or {},'status':r.status,'created_at':r.created_at.isoformat()} for r in rows]

@router.get('/trade-interests/{reference}/matches')
def interest_matches(reference:str,account:Account=Depends(require_account),db:Session=Depends(get_db)):
    """Explainable exact-product matching; only the owning customer can request results.

    This never asserts funds, capacity allocation, supplier verification, or banking approval.
    """
    requirement=db.scalar(select(TradeInterest).where(
        TradeInterest.reference==reference,TradeInterest.owner_id==account.id))
    if requirement is None: raise HTTPException(404,'Trade request not found')
    open_pools=db.scalars(select(TradePool).where(
        TradePool.status=='APPROVED_OPEN',
        TradePool.route==requirement.route,
        TradePool.category_slug==requirement.category_slug,
        TradePool.product_slug==requirement.product_slug
    ).order_by(TradePool.created_at.desc())).all()
    matched=[]
    for pool in open_pools:
        if pool.destination.strip().casefold()!=requirement.destination.strip().casefold(): continue
        if requirement.total_budget_kes<pool.minimum_kes:continue
        if requirement.route in ('Import','Export') and requirement.route_details and (not pool.route_details or any(requirement.route_details.get(k)!=pool.route_details.get(k) for k in ('origin_country','destination_country','mode','destination_terminal','origin_place'))):continue
        if not pool_public(pool, db)['accepting_requests']:continue
        # For unlisted products, a matching generic slug does not prove equivalence.
        if requirement.category_slug=='other-not-listed' and (
           requirement.other_description.strip().casefold()!=pool.other_description.strip().casefold()
        ):continue
        matched.append({**pool_public(pool, db),'availability':'OPEN_FOR_REQUESTS',
            'availability_note':'Participation and funding remain subject to review; a vacancy is not guaranteed.',
            'match_reasons':['Same trade route','Exact catalogue product',
            'Same destination','Budget meets proposed minimum']})
    return {'request_reference':reference,'matches':matched,
        'next_action':'SELECT_OPEN_POOL' if matched else 'CREATE_POOL',
        'your_request_status':requirement.status,
        'note':'Rule-based matching only. Neither eligibility nor funding is approved.'}

class PoolIn(BaseModel):
    route:str
    category_slug:str
    product_slug:str
    other_description:str=Field(default='',max_length=500)
    destination:str=Field(min_length=2,max_length=100)
    route_details:dict[str,str]=Field(default_factory=dict)
    target_kes:int=Field(ge=10_000,le=1_000_000_000)
    minimum_kes:int=Field(ge=1_000,le=1_000_000_000)
    application_limit:int=Field(default=20,ge=1,le=500)

@router.post('/pools',status_code=201)
def create_pool(req:PoolIn,account:Account=Depends(require_account),db:Session=Depends(get_db)):
    if req.route not in ROUTES: raise HTTPException(422,'Invalid route')
    if req.minimum_kes>req.target_kes: raise HTTPException(422,'Minimum cannot exceed target')
    check_category(db,req.category_slug,req.product_slug,req.other_description)
    check_route_details(req.route,req.route_details)
    p=TradePool(creator_id=account.id,reference=ref('POOL'),**req.model_dump())
    db.add(p);db.commit();db.refresh(p)
    return {'reference':p.reference,'status':p.status,'message':'Pool proposal saved for review; it is not public or ready for payment.'}

def pool_public(p, db=None):
    """Public, anonymous APPLICATION capacity, not seller stock or confirmed financing."""
    active = 0
    if db is not None:
        active = int(db.scalar(select(func.count(PoolMembership.id)).where(
            PoolMembership.pool_id == p.id, PoolMembership.status == 'PENDING_ELIGIBILITY')) or 0)
    remaining = max(0, p.application_limit - active)
    is_open = p.status == 'APPROVED_OPEN' and remaining > 0
    return {'reference':p.reference,'route':p.route,'category_slug':p.category_slug,'product_slug':p.product_slug,'revision':p.revision,
            'destination':p.destination,'route_details':p.route_details or {},'target_kes':p.target_kes,'minimum_kes':p.minimum_kes,
            'status':p.status,'application_limit':p.application_limit,
            'pending_applications':active,'application_places_left':remaining if p.status in ('APPROVED_OPEN','APPROVED_FULL') else None,
            'accepting_requests':is_open,
            'availability_label':'Accepting applications' if is_open else 'Full / not accepting applications' if p.status in ('APPROVED_OPEN','APPROVED_FULL') else 'Awaiting review',
            'capacity_note':'Application places only; no supplier inventory, trade finance or contract is confirmed.',
            'created_at':p.created_at.isoformat()}

@router.get('/pools')
def public_pools(db:Session=Depends(get_db),route:str|None=None,category:str|None=None):
    query=select(TradePool).where(TradePool.status.in_(['APPROVED_OPEN','APPROVED_FULL']))
    if route: query=query.where(TradePool.route==route)
    if category: query=query.where(TradePool.category_slug==category)
    return [pool_public(r, db) for r in db.scalars(query.order_by(TradePool.id.desc())).all()]

@router.get('/pools/mine')
def my_pools(account:Account=Depends(require_account),db:Session=Depends(get_db)):
    rows=db.scalars(select(TradePool).where(TradePool.creator_id==account.id,TradePool.status.notin_(['DELETED_BY_CREATOR','DELETED_BY_ADMIN'])).order_by(TradePool.id.desc())).all()
    return [pool_public(r) for r in rows]

@router.get('/pools/{reference}')
def pool_detail(reference:str, db:Session=Depends(get_db)):
    """Read the anonymised information for one reviewed pool. No personal data."""
    pool=db.scalar(select(TradePool).where(
        TradePool.reference==reference, TradePool.status.in_(['APPROVED_OPEN','APPROVED_FULL'])))
    if pool is None: raise HTTPException(404,'No reviewed pool with that reference')
    return pool_public(pool, db)

class JoinIn(BaseModel):
    proposed_kes:int=Field(ge=1000,le=1_000_000_000)

@router.post('/pools/{reference}/request-to-join',status_code=201)
def request_join(reference:str,req:JoinIn,account:Account=Depends(require_account),db:Session=Depends(get_db)):
    pool=db.scalar(select(TradePool).where(TradePool.reference==reference,TradePool.status=='APPROVED_OPEN').with_for_update())
    if pool is None: raise HTTPException(404,'No approved open pool with that reference')
    applications=db.scalar(select(func.count(PoolMembership.id)).where(
        PoolMembership.pool_id==pool.id,PoolMembership.status=='PENDING_ELIGIBILITY')) or 0
    if applications>=pool.application_limit: raise HTTPException(409,'This pool has reached its application limit')
    if req.proposed_kes<pool.minimum_kes: raise HTTPException(422,'Below stated minimum')
    existing=db.scalar(select(PoolMembership).where(PoolMembership.pool_id==pool.id,PoolMembership.account_id==account.id))
    if existing: raise HTTPException(409,'You already requested to join this pool')
    db.add(PoolMembership(pool_id=pool.id,account_id=account.id,proposed_kes=req.proposed_kes))
    db.commit()
    return {'status':'PENDING_ELIGIBILITY','message':'Your request was received privately. No funds have been collected.'}

@router.get('/admin/overview')
def admin_overview(account:Account=Depends(require_account),db:Session=Depends(get_db)):
    if account.role not in {'admin','owner'}: raise HTTPException(403,'Admin permission required')
    return {'accounts':db.scalar(select(func.count(Account.id))),
            'pool_proposals':db.scalar(select(func.count(TradePool.id))),
            'trade_requests':db.scalar(select(func.count(TradeInterest.id))),
            'pending_reviews':db.scalar(select(func.count(TradePool.id)).where(TradePool.status=='PENDING_REVIEW')),
            'open_pools':db.scalar(select(func.count(TradePool.id)).where(TradePool.status=='APPROVED_OPEN')),
            'active_accounts':db.scalar(select(func.count(Account.id)).where(Account.status=='ACTIVE'))}

@router.get('/admin/pending-pools')
def pending_pools(account:Account=Depends(require_account),db:Session=Depends(get_db)):
    if account.role not in {'admin','owner'}: raise HTTPException(403,'Admin permission required')
    return [pool_public(p, db) for p in db.scalars(select(TradePool).where(TradePool.status=='PENDING_REVIEW')).all()]

@router.post('/admin/pools/{reference}/approve')
def approve_pool(reference:str,account:Account=Depends(require_account),db:Session=Depends(get_db)):
    if os.getenv('ALLOW_POOL_PUBLICATION','false').lower() != 'true': raise HTTPException(403,'Public pool publication disabled pending commercial verification')
    if account.role not in {'admin','owner'}: raise HTTPException(403,'Admin permission required')
    p=db.scalar(select(TradePool).where(TradePool.reference==reference,TradePool.status=='PENDING_REVIEW'))
    if p is None: raise HTTPException(404,'Unknown or previously reviewed pool')
    # Commercial-only review: financing/product eligibility must be checked separately.
    p.status='APPROVED_OPEN';p.reviewed_by=account.id;p.updated_at=datetime.now(timezone.utc);p.revision+=1;audit(db,account.id,'pool_approved',p.reference);notice(db,p.creator_id,'Pool reviewed',f'Your pool {p.reference} has passed the marketplace visibility review. No funding or supplier is guaranteed.');db.commit()
    return pool_public(p, db)

@router.get('/pool-memberships/mine')
def my_memberships(account:Account=Depends(require_account),db:Session=Depends(get_db)):
    rows=db.execute(select(PoolMembership,TradePool).join(TradePool,PoolMembership.pool_id==TradePool.id)
          .where(PoolMembership.account_id==account.id).order_by(PoolMembership.id.desc())).all()
    return [{'reference':p.reference,'product_slug':p.product_slug,'proposed_kes':m.proposed_kes,'status':m.status} for m,p in rows]

@router.post('/pools/{reference}/withdraw')
def withdraw(reference:str,account:Account=Depends(require_account),db:Session=Depends(get_db)):
    membership=db.scalar(select(PoolMembership).join(TradePool,PoolMembership.pool_id==TradePool.id)
         .where(TradePool.reference==reference,PoolMembership.account_id==account.id))
    if membership is None:raise HTTPException(404,'No matching membership')
    if membership.status!='PENDING_ELIGIBILITY':raise HTTPException(409,'This request cannot be withdrawn automatically')
    membership.status='WITHDRAWN';db.commit()
    return {'status':'WITHDRAWN','charged_kes':0,'message':'Request withdrawn. No funds were collected and no fee was charged.'}

@router.post('/pools/{reference}/cancel-proposal')
def cancel_pool_proposal(reference:str,account:Account=Depends(require_account),db:Session=Depends(get_db)):
    pool=db.scalar(select(TradePool).where(TradePool.reference==reference,TradePool.creator_id==account.id))
    if pool is None:raise HTTPException(404,'Pool proposal unavailable')
    if pool.status!='PENDING_REVIEW':raise HTTPException(409,'Only pending proposals may be cancelled')
    pool.status='CANCELLED_BY_CREATOR';db.commit()
    return {'status':pool.status,'charged_kes':0}


@router.post('/pools/{reference}/close')
def close_nonexecuting_pool(reference:str,account:Account=Depends(require_account),db:Session=Depends(get_db)):
    """End a pool before any executable commitment; keep records, alert applicants.

    At present TradePool has only applications and NO bank funding or purchase execution.
    Once real contracts are introduced, this endpoint must use contractual commitment guards.
    """
    row=db.scalar(select(TradePool).where(TradePool.reference==reference).with_for_update())
    if row is None or (row.creator_id!=account.id and account.role not in {'admin','owner'}):raise HTTPException(404,'Pool not found')
    if row.status not in {'PENDING_REVIEW','APPROVED_OPEN','APPROVED_FULL'}:
        raise HTTPException(409,'This pool cannot be closed directly. Contact support')
    memberships=db.scalars(select(PoolMembership).where(PoolMembership.pool_id==row.id)).all()
    if any(m.status not in {'PENDING_ELIGIBILITY','RECONFIRM_REQUIRED','WITHDRAWN','POOL_CLOSED'} for m in memberships):
        raise HTTPException(409,'The pool has commitments that require operator review before closing')
    row.status='CLOSED_BY_ADMIN' if row.creator_id!=account.id else 'CLOSED_BY_CREATOR'
    row.revision+=1
    for m in memberships:
        if m.status in {'PENDING_ELIGIBILITY','RECONFIRM_REQUIRED'}:
            m.status='POOL_CLOSED'
            notice(db,m.account_id,'Pool closed by creator' if row.creator_id==account.id else 'Pool closed by administrator',f'The application pool {row.reference} has closed before any commercial order. No funds were collected.')
    audit(db,account.id,'pool_closed_before_execution',row.reference)
    notice(db,row.creator_id,'Pool closed',f'Pool {row.reference} was closed before execution.')
    db.commit()
    return {'status':row.status,'charged_kes':0,'notified_applicants':sum(m.status=='POOL_CLOSED' for m in memberships)}

@router.delete('/pools/{reference}')
def delete_own_pending_pool(reference:str, account:Account=Depends(require_account), db:Session=Depends(get_db)):
    """Remove an unapproved pool from its creator's dashboard, preserving a private audit trail.

    No commercial commitments are affected: pending proposals are the only deletable
    state and any existing participation record is a hard conflict.
    """
    pool=db.scalar(select(TradePool).where(TradePool.reference==reference).with_for_update())
    if pool is None or pool.status in {'DELETED_BY_CREATOR','DELETED_BY_ADMIN'}:
        raise HTTPException(404, 'Pool not found')
    elevated=account.role in {'admin','owner'}
    if pool.creator_id!=account.id and not elevated:raise HTTPException(404,'Pool not found')
    if not elevated and pool.status!='PENDING_REVIEW':
        raise HTTPException(409, 'Only your own unapproved pending pool can be deleted.')
    if elevated and pool.status not in {'PENDING_REVIEW','APPROVED_OPEN','APPROVED_FULL'}:
        raise HTTPException(409, 'This pool cannot be removed while in this state')
    member_count=db.scalar(select(func.count(PoolMembership.id)).where(PoolMembership.pool_id==pool.id)) or 0
    if member_count:
        raise HTTPException(409, 'Pool with existing participation records cannot be deleted automatically')
    pool.status='DELETED_BY_ADMIN' if elevated and pool.creator_id!=account.id else 'DELETED_BY_CREATOR'
    pool.revision+=1
    audit(db,account.id,'pool_soft_deleted',pool.reference)
    notice(db,pool.creator_id,'Pool removed',f'Pool {pool.reference} was removed before trade execution by an authorised operator.' if elevated else f'Your pool {pool.reference} was removed.')
    db.commit()
    return {'status':pool.status,'deleted':True,'charged_kes':0,'message':'Pool removed from public/member views. Audit records are retained.'}


# CMS data is independent of partner banking and financial operations.
def admin_required(account:Account):
    if account.role not in {'admin','owner'} or account.status!='ACTIVE':raise HTTPException(403,'Administrator access required')
    if os.getenv('ENABLE_ADMIN_CMS','false').lower()!='true':
        raise HTTPException(403,'Content management is disabled in this environment')

def section_public(row):
    return {'id':row.id,'title':row.title,'body':row.body,'media_id':row.media_id,
            'image_url':f'/api/media/{row.media_id}' if row.media_id else None,
            'published':row.published,'sort_order':row.sort_order}

@router.get('/content/sections')
def published_sections(db:Session=Depends(get_db)):
    rows=db.scalars(select(SiteSection).where(SiteSection.published==True).order_by(SiteSection.sort_order,SiteSection.id)).all()
    return [section_public(r) for r in rows]

@router.get('/media/{media_id}')
def published_media(media_id:int,db:Session=Depends(get_db)):
    reference=db.scalar(select(SiteSection.id).where(SiteSection.media_id==media_id,SiteSection.published==True))
    if not reference:raise HTTPException(404,'Image not published')
    media=db.get(MediaAsset,media_id)
    if not media:raise HTTPException(404,'Media unavailable')
    return Response(media.content,media_type=media.mime,headers={'Cache-Control':'public, max-age=300','X-Content-Type-Options':'nosniff'})

@router.get('/admin/content/sections')
def admin_sections(account:Account=Depends(require_account),db:Session=Depends(get_db)):
    admin_required(account)
    return [section_public(x) for x in db.scalars(select(SiteSection).order_by(SiteSection.sort_order,SiteSection.id)).all()]

class SectionIn(BaseModel):
    title:str=Field(min_length=3,max_length=160)
    body:str=Field(min_length=10,max_length=2500)
    media_id:int|None=None
    published:bool=False
    sort_order:int=Field(default=0,ge=-100,le=1000)

@router.post('/admin/content/sections',status_code=201)
def create_section(req:SectionIn,account:Account=Depends(require_account),db:Session=Depends(get_db)):
    admin_required(account)
    if req.media_id and not db.get(MediaAsset,req.media_id):raise HTTPException(422,'Image does not exist')
    row=SiteSection(**req.model_dump());db.add(row);db.flush()
    audit(db,account.id,'content_created',str(row.id));db.commit()
    return section_public(row)

@router.put('/admin/content/sections/{section_id}')
def change_section(section_id:int,req:SectionIn,account:Account=Depends(require_account),db:Session=Depends(get_db)):
    admin_required(account)
    row=db.get(SiteSection,section_id)
    if not row:raise HTTPException(404,'Content unavailable')
    if req.media_id and not db.get(MediaAsset,req.media_id):raise HTTPException(422,'Image does not exist')
    for k,v in req.model_dump().items():setattr(row,k,v)
    audit(db,account.id,'content_updated',str(section_id));db.commit()
    return section_public(row)

@router.delete('/admin/content/sections/{section_id}')
def remove_section(section_id:int,account:Account=Depends(require_account),db:Session=Depends(get_db)):
    admin_required(account)
    row=db.get(SiteSection,section_id)
    if not row:raise HTTPException(404,'Content unavailable')
    db.delete(row);audit(db,account.id,'content_deleted',str(section_id));db.commit()
    return {'deleted':True}

@router.post('/admin/media',status_code=201)
async def upload_media(file:UploadFile=File(...),account:Account=Depends(require_account),db:Session=Depends(get_db)):
    admin_required(account)
    if file.content_type not in {'image/jpeg','image/png','image/webp'}:raise HTTPException(415,'JPEG, PNG or WebP images only')
    data=await file.read(1_048_577)
    if len(data)>1_048_576 or not data:raise HTTPException(413,'Image must be 1 MB or smaller')
    try:
        im=Image.open(BytesIO(data));im.verify()
        im=Image.open(BytesIO(data))
        if im.width>4000 or im.height>4000 or im.width<64 or im.height<64:raise ValueError('Invalid dimensions')
        mime={'JPEG':'image/jpeg','PNG':'image/png','WEBP':'image/webp'}.get(im.format)
        if mime!=file.content_type:raise ValueError('MIME mismatch')
    except (UnidentifiedImageError,ValueError,OSError):raise HTTPException(422,'Invalid or unsupported image')
    asset=MediaAsset(filename=(file.filename or 'image')[:120],mime=mime,content=data,created_by=account.id)
    db.add(asset);db.flush();audit(db,account.id,'media_uploaded',str(asset.id));db.commit()
    return {'id':asset.id,'filename':asset.filename,'mime':mime,'size':len(data)}


# --- Owner Control Centre: explicit server-enforced separation of customer and operator tasks ---
ADMIN_ROLES={'admin','owner'}

@router.get('/pools/{reference}/manage')
def manage_pool(reference:str,account:Account=Depends(require_account),db:Session=Depends(get_db)):
    row=db.scalar(select(TradePool).where(TradePool.reference==reference))
    if row is None or (account.role not in ADMIN_ROLES and row.creator_id!=account.id):
        raise HTTPException(404,'Pool not found')
    return {**pool_public(row,db),'other_description':row.other_description,
        'can_edit':account.role in ADMIN_ROLES or row.status=='PENDING_REVIEW',
        'creator_id':row.creator_id if account.role in ADMIN_ROLES else None,
        'editor_policy':'Creator can edit while pending; reviewed pools require administrator review. Modifying an approved pool suspends publication and may require new participant consent.'}

class PoolRevisionIn(PoolIn):
    expected_revision:int=Field(ge=1)

@router.patch('/pools/{reference}')
def revise_pool(reference:str,req:PoolRevisionIn,account:Account=Depends(require_account),db:Session=Depends(get_db)):
    pool=db.scalar(select(TradePool).where(TradePool.reference==reference).with_for_update())
    privileged=account.role in ADMIN_ROLES
    if pool is None or (not privileged and pool.creator_id!=account.id):raise HTTPException(404,'Pool not found')
    if pool.status not in {'PENDING_REVIEW','APPROVED_OPEN','APPROVED_FULL'}:
        raise HTTPException(409,'Closed or deleted pools cannot be edited')
    if not privileged and pool.status!='PENDING_REVIEW':
        raise HTTPException(403,'A reviewed pool may only be changed by an administrator')
    if pool.revision!=req.expected_revision:
        raise HTTPException(409,'Another update was saved first. Refresh and review before editing')
    if req.route not in ROUTES or req.minimum_kes>req.target_kes:raise HTTPException(422,'Invalid route or pool budget')
    check_category(db,req.category_slug,req.product_slug,req.other_description)
    check_route_details(req.route,req.route_details)
    previous=pool.status
    # All edits here are material. Freeze an approved pool and notify applicants before changes.
    participants=db.scalars(select(PoolMembership).where(
        PoolMembership.pool_id==pool.id,PoolMembership.status=='PENDING_ELIGIBILITY')).all()
    for key,val in req.model_dump(exclude={'expected_revision'}).items():setattr(pool,key,val)
    pool.revision+=1
    pool.updated_at=datetime.now(timezone.utc)
    if previous in {'APPROVED_OPEN','APPROVED_FULL'}:
        pool.status='PENDING_REVIEW'
        pool.reviewed_by=None
        for part in participants:
            part.status='RECONFIRM_REQUIRED'
            notice(db,part.account_id,'Pool terms changed',f'Terms for pool {pool.reference} changed. Your previous application needs review; no funds were collected.')
    audit(db,account.id,'pool_updated_by_operator' if privileged else 'pool_updated_by_creator',pool.reference)
    notice(db,pool.creator_id,'Pool updated',f'Pool {pool.reference} has been updated and awaits review.' if previous!='PENDING_REVIEW' else f'Pool {pool.reference} was updated.')
    db.commit()
    return {**pool_public(pool,db),'message':'Changes saved. Approved-pool publication is suspended pending another review.' if previous!='PENDING_REVIEW' else 'Changes saved.'}

@router.get('/admin/pools')
def operator_pools(account:Account=Depends(require_account),db:Session=Depends(get_db),limit:int=50):
    if account.role not in ADMIN_ROLES:raise HTTPException(403,'Administrator permission required')
    rows=db.scalars(select(TradePool).order_by(TradePool.id.desc()).limit(max(1,min(limit,100)))).all()
    return [{**pool_public(p,db),'creator_id':p.creator_id} for p in rows]

@router.get('/admin/accounts')
def operator_accounts(account:Account=Depends(require_account),db:Session=Depends(get_db)):
    if account.role not in ADMIN_ROLES:raise HTTPException(403,'Administrator permission required')
    records=db.scalars(select(Account).order_by(Account.id.desc()).limit(100)).all()
    return [{'id':x.id,'business_name':x.business_name,'business_type':x.business_type,'role':x.role,
             'status':x.status,'verification':x.verification,'created_at':x.created_at.isoformat()} for x in records]

@router.get('/admin/audit')
def operator_audit(account:Account=Depends(require_account),db:Session=Depends(get_db)):
    if account.role not in ADMIN_ROLES:raise HTTPException(403,'Administrator permission required')
    events=db.scalars(select(AuditEvent).order_by(AuditEvent.id.desc()).limit(100)).all()
    return [{'id':x.id,'action':x.action,'target':x.target,'actor_id':x.actor_id,'recorded_at':x.recorded_at.isoformat()} for x in events]

class RoleChangeIn(BaseModel):
    role:str

@router.patch('/admin/accounts/{account_id}/role')
def change_staff_role(account_id:int,req:RoleChangeIn,actor:Account=Depends(require_account),db:Session=Depends(get_db)):
    if actor.role!='owner':raise HTTPException(403,'Only the platform owner can grant administrative roles')
    if req.role not in {'member','admin'}:raise HTTPException(422,'Invalid staff role')
    row=db.get(Account,account_id)
    if row is None or row.status!='ACTIVE':raise HTTPException(404,'Active account not found')
    if row.role=='owner' or row.id==actor.id:raise HTTPException(409,'Owner role cannot be changed from this endpoint')
    row.role=req.role
    db.query(AuthSession).filter(AuthSession.account_id==row.id).delete(synchronize_session=False)
    audit(db,actor.id,'staff_role_changed',str(row.id))
    notice(db,row.id,'Your platform access changed','Your assigned platform role has changed. Please sign in again.')
    db.commit()
    return {'id':row.id,'role':row.role,'sessions_revoked':True}

@router.post('/pools/{reference}/reconfirm')
def reconfirm_changed_pool(reference:str, req:JoinIn,account:Account=Depends(require_account),db:Session=Depends(get_db)):
    """Explicit opt-in after an operator's material update; never infer acceptance."""
    pool=db.scalar(select(TradePool).where(TradePool.reference==reference,TradePool.status=='APPROVED_OPEN').with_for_update())
    if pool is None:raise HTTPException(409,'Pool is not currently open for reconfirmation')
    member=db.scalar(select(PoolMembership).where(PoolMembership.pool_id==pool.id,PoolMembership.account_id==account.id))
    if member is None or member.status!='RECONFIRM_REQUIRED':raise HTTPException(409,'No updated terms to reconfirm')
    if req.proposed_kes<pool.minimum_kes:raise HTTPException(422,'New proposed contribution is below the updated minimum')
    pending=db.scalar(select(func.count(PoolMembership.id)).where(PoolMembership.pool_id==pool.id,PoolMembership.status=='PENDING_ELIGIBILITY')) or 0
    if pending>=pool.application_limit:raise HTTPException(409,'Pool has reached the current application limit')
    member.proposed_kes=req.proposed_kes
    member.status='PENDING_ELIGIBILITY'
    audit(db,account.id,'pool_revised_terms_reconfirmed',reference)
    db.commit()
    return {'status':'PENDING_ELIGIBILITY','message':'Your request to participate under the revised terms is recorded. Eligibility and funding are not approved.'}
