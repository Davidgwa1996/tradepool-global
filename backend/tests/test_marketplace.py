"""Isolation, registration, private proposals and deliberate banking restrictions."""
import os
os.environ['DATABASE_URL']='sqlite://'
os.environ['ALLOW_BETA_SIGNUPS']='true'
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from app import db, models
from app.main import app
from app.seed import seed_catalogue

# Reuse the in-memory SQLite connection across test requests.
db.engine.dispose()
from sqlalchemy import create_engine
engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
db.engine=engine
db.SessionLocal.configure(bind=engine)
models.Base.metadata.create_all(engine)
with db.SessionLocal() as session: seed_catalogue(session)

client=TestClient(app)

def registered(address):
    r=client.post('/api/auth/signup',json={'email':address,'password':'some-long-password!2026','display_name':'Test Retailer','business_name':'Example Trading Ltd'})
    assert r.status_code==201,r.text
    return {'Authorization':'Bearer '+r.json()['session_token']}

def test_health_catalogue_no_demo():
    assert client.get('/health').json()['bank_integrations'] is False
    assert len(client.get('/api/catalogue').json()['categories'])>=20
    assert client.get('/api/demo/stats').status_code==404

def test_signup_profile_session():
    h=registered('user1@example.test')
    assert client.get('/api/auth/me',headers=h).json()['email']=='user1@example.test'
    assert client.post('/api/auth/signup',json={'email':'user1@example.test','password':'anotherstrongsecret2026','display_name':'Test','business_name':'Sample'}).status_code==409
    assert client.post('/api/auth/logout',headers=h).status_code==200
    assert client.get('/api/auth/me',headers=h).status_code==401

def test_private_pool_creation_and_isolation():
    h1=registered('user2@example.test');h2=registered('user3@example.test')
    pool={'route':'Import','category_slug':'electronics-ict','product_slug':'phone-accessories','destination':'Nairobi','target_kes':2000000,'minimum_kes':200000}
    p=client.post('/api/pools',headers=h1,json=pool)
    assert p.status_code==201,p.text
    assert p.json()['status']=='PENDING_REVIEW'
    assert client.get('/api/pools').json()==[]
    assert client.get('/api/pools/mine',headers=h1).json()[0]['reference']==p.json()['reference']
    assert client.get('/api/pools/mine',headers=h2).json()==[]
    assert client.post('/api/pools',json=pool).status_code==401
    assert client.post('/api/pools/'+p.json()['reference']+'/request-to-join',headers=h2,json={'proposed_kes':200000}).status_code==404
    assert client.get('/api/admin/pending-pools',headers=h1).status_code==403

def test_trade_interest_private_and_finance_boundaries():
    h1=registered('user4@example.test');h2=registered('user5@example.test')
    interest={'route':'Import','category_slug':'electronics-ict','product_slug':'phone-accessories',
              'funding_mode':'partial','total_budget_kes':200000,'self_funds_kes':80000,'destination':'Nairobi'}
    r=client.post('/api/trade-interests',headers=h1,json=interest)
    assert r.status_code==201,r.text
    assert r.json()['status']=='AWAITING_ELIGIBILITY_REVIEW'
    assert client.get('/api/trade-interests/mine',headers=h1).json()[0]['reference']==r.json()['reference']
    assert client.get('/api/trade-interests/mine',headers=h2).json()==[]
    interest['funding_mode']='self'
    assert client.post('/api/trade-interests',headers=h1,json=interest).status_code==422
    assert client.post('/api/auth/login',json={'email':'user4@example.test','password':'wrong-password'}).status_code==401

def test_reject_invalid_pool():
    h=registered('user6@example.test')
    assert client.post('/api/pools',headers=h,json={'route':'Import','category_slug':'fake','product_slug':'fake','destination':'Nairobi','target_kes':200000,'minimum_kes':300000}).status_code==422

def test_beta_signup_gate(monkeypatch):
    monkeypatch.setenv('ALLOW_BETA_SIGNUPS','false')
    r=client.post('/api/auth/signup',json={'email':'closed@example.test','password':'some-long-password!2026','display_name':'Test','business_name':'Company'})
    assert r.status_code==403

def test_approved_pool_join_and_free_withdraw():
    from sqlalchemy import select
    h1=registered('poolowner@example.test');h2=registered('poolguest@example.test')
    p=client.post('/api/pools',headers=h1,json={'route':'Import','category_slug':'electronics-ict','product_slug':'phone-accessories','destination':'Nairobi','target_kes':2000000,'minimum_kes':200000}).json()
    with db.SessionLocal() as session:
        row=session.scalar(select(models.TradePool).where(models.TradePool.reference==p['reference']))
        row.status='APPROVED_OPEN';session.commit()
    assert client.post('/api/pools/'+p['reference']+'/request-to-join',headers=h2,json={'proposed_kes':10000}).status_code==422
    assert client.post('/api/pools/'+p['reference']+'/request-to-join',headers=h2,json={'proposed_kes':200000}).status_code==201
    assert client.get('/api/pool-memberships/mine',headers=h1).json()==[]
    assert client.get('/api/pool-memberships/mine',headers=h2).json()[0]['status']=='PENDING_ELIGIBILITY'
    withdrawn=client.post('/api/pools/'+p['reference']+'/withdraw',headers=h2)
    assert withdrawn.status_code==200 and withdrawn.json()['charged_kes']==0
    assert client.post('/api/pools/'+p['reference']+'/withdraw',headers=h2).status_code==409

def test_private_exact_match_and_no_match_fallback():
    from sqlalchemy import select
    owner=registered('match-owner@example.test')
    stranger=registered('match-stranger@example.test')
    intent={'route':'Import','category_slug':'electronics-ict','product_slug':'phone-accessories',
            'funding_mode':'self','total_budget_kes':200000,'self_funds_kes':200000,'destination':'Kisumu'}
    req=client.post('/api/trade-interests',headers=owner,json=intent).json()['reference']
    url=f'/api/trade-interests/{req}/matches'
    unauth=client.get(url)
    assert unauth.status_code==401
    assert client.get(url,headers=stranger).status_code==404
    before=client.get(url,headers=owner).json()
    assert before['next_action']=='CREATE_POOL' and before['matches']==[]
    pool={'route':'Import','category_slug':'electronics-ict','product_slug':'phone-accessories',
          'destination':'Kisumu','target_kes':2_000_000,'minimum_kes':200000}
    pending=client.post('/api/pools',headers=stranger,json=pool).json()['reference']
    assert client.get(url,headers=owner).json()['matches']==[]
    with db.SessionLocal() as session:
        row=session.scalar(select(models.TradePool).where(models.TradePool.reference==pending))
        row.status='APPROVED_OPEN';session.commit()
    matched=client.get(url,headers=owner).json()
    assert matched['next_action']=='SELECT_OPEN_POOL'
    assert len(matched['matches'])==1
    assert matched['matches'][0]['reference']==pending
    assert 'account_id' not in matched['matches'][0]
    assert matched['matches'][0]['availability']=='OPEN_FOR_REQUESTS'
    with db.SessionLocal() as session:
        row=session.scalar(select(models.TradePool).where(models.TradePool.reference==pending))
        row.status='APPROVED_FULL';session.commit()
    assert client.get(url,headers=owner).json()['matches']==[]
    assert any(p['status']=='APPROVED_FULL' for p in client.get('/api/pools').json())
    over_limit={**intent,'total_budget_kes':199999,'self_funds_kes':199999}
    newer=client.post('/api/trade-interests',headers=owner,json=over_limit).json()['reference']
    assert client.get(f'/api/trade-interests/{newer}/matches',headers=owner).json()['matches']==[]


def test_public_pool_application_capacity_signup_gate_and_withdrawal():
    from sqlalchemy import select
    creator=registered('capacity-owner-2026@example.test')
    applicant=registered('capacity-applicant-2026@example.test')
    extra=registered('capacity-extra-2026@example.test')
    payload={'route':'Import','category_slug':'electronics-ict','product_slug':'phone-accessories',
             'destination':'Nairobi','target_kes':2000000,'minimum_kes':200000,'application_limit':1}
    made=client.post('/api/pools',headers=creator,json=payload)
    assert made.status_code==201,made.text
    code=made.json()['reference']
    with db.SessionLocal() as session:
        item=session.scalar(select(models.TradePool).where(models.TradePool.reference==code))
        item.status='APPROVED_OPEN';session.commit()
    public=client.get('/api/pools').json()
    initial=next(x for x in public if x['reference']==code)
    assert client.get(f'/api/pools/{code}').status_code==200
    assert client.get(f'/api/pools/{code}').json()['reference']==code
    assert initial['application_places_left']==1 and initial['accepting_requests'] is True
    assert 'account_id' not in initial and 'email' not in initial
    unauth=client.post(f'/api/pools/{code}/request-to-join',json={'proposed_kes':200000})
    assert unauth.status_code==401
    accepted=client.post(f'/api/pools/{code}/request-to-join',headers=applicant,json={'proposed_kes':200000})
    assert accepted.status_code==201,accepted.text
    blocked=client.post(f'/api/pools/{code}/request-to-join',headers=extra,json={'proposed_kes':200000})
    assert blocked.status_code==409
    full=next(x for x in client.get('/api/pools').json() if x['reference']==code)
    assert full['application_places_left']==0 and full['accepting_requests'] is False
    withdrawn=client.post(f'/api/pools/{code}/withdraw',headers=applicant)
    assert withdrawn.status_code==200 and withdrawn.json()['charged_kes']==0
    reopened=next(x for x in client.get('/api/pools').json() if x['reference']==code)
    assert reopened['application_places_left']==1 and reopened['accepting_requests'] is True
    result=client.post(f'/api/pools/{code}/request-to-join',headers=extra,json={'proposed_kes':200000})
    assert result.status_code==201,result.text


def test_application_limit_validation():
    user=registered('bad-limit-2026@example.test')
    body={'route':'Buy Local','category_slug':'electronics-ict','product_slug':'phone-accessories',
          'destination':'Nairobi','target_kes':2000000,'minimum_kes':200000,'application_limit':0}
    assert client.post('/api/pools',headers=user,json=body).status_code==422


def test_structured_kenya_import_route_is_private_and_validated():
    h=registered('routecheck@example.test')
    base={'route':'Import','category_slug':'electronics-ict','product_slug':'phone-accessories',
      'funding_mode':'self','total_budget_kes':200000,'self_funds_kes':200000,'destination':'Nairobi',
      'route_details':{'origin_country':'China','origin_place':'Shanghai','destination_country':'Kenya',
         'destination_terminal':'Port of Mombasa','mode':'Sea','delivery_city':'Nairobi'}}
    r=client.post('/api/trade-interests',headers=h,json=base)
    assert r.status_code==201,r.text
    saved=client.get('/api/trade-interests/mine',headers=h).json()[0]
    assert saved['route_details']['origin_country']=='China'
    base['route_details']['destination_country']='Uganda'
    assert client.post('/api/trade-interests',headers=h,json=base).status_code==422
    base['route_details']['destination_country']='Kenya'
    base['route_details']['destination_terminal']='Malaba border'
    assert client.post('/api/trade-interests',headers=h,json=base).status_code==422


def test_delete_only_own_unapproved_pool_and_keep_audit():
    from sqlalchemy import select
    owner=registered('deleteowner-2026@example.test')
    stranger=registered('deletestranger-2026@example.test')
    payload={'route':'Buy Local','category_slug':'electronics-ict','product_slug':'phone-accessories',
             'destination':'Nairobi','target_kes':200000,'minimum_kes':10000}
    created=client.post('/api/pools',headers=owner,json=payload)
    assert created.status_code==201,created.text
    ref=created.json()['reference']
    assert client.delete(f'/api/pools/{ref}').status_code==401
    assert client.delete(f'/api/pools/{ref}',headers=stranger).status_code==404
    done=client.delete(f'/api/pools/{ref}',headers=owner)
    assert done.status_code==200,done.text
    assert done.json()['deleted'] is True and done.json()['charged_kes']==0
    assert not any(x['reference']==ref for x in client.get('/api/pools/mine',headers=owner).json())
    assert client.delete(f'/api/pools/{ref}',headers=owner).status_code==404
    with db.SessionLocal() as session:
        record=session.scalar(select(models.TradePool).where(models.TradePool.reference==ref))
        assert record is not None and record.status=='DELETED_BY_CREATOR'

def test_approved_pool_must_not_be_deletable():
    from sqlalchemy import select
    owner=registered('deleteactive-2026@example.test')
    payload={'route':'Buy Local','category_slug':'electronics-ict','product_slug':'phone-accessories',
             'destination':'Nairobi','target_kes':200000,'minimum_kes':10000}
    created=client.post('/api/pools',headers=owner,json=payload).json()['reference']
    with db.SessionLocal() as session:
        record=session.scalar(select(models.TradePool).where(models.TradePool.reference==created))
        record.status='APPROVED_OPEN';session.commit()
    assert client.delete(f'/api/pools/{created}',headers=owner).status_code==409


def test_profile_update_private_and_business_reverification():
    owner=registered('editor2026@example.test')
    other=registered('editstranger2026@example.test')
    payload={'display_name':'Sample Director','business_name':'New Acme Supply',
             'business_type':'Supplier','home_city':'Mombasa'}
    assert client.patch('/api/auth/profile',json=payload).status_code==401
    r=client.patch('/api/auth/profile',headers=owner,json=payload)
    assert r.status_code==200,r.text
    assert r.json()['business_name']=='New Acme Supply'
    assert r.json()['verification']=='UNVERIFIED'
    assert client.get('/api/auth/me',headers=other).json()['business_name']!='New Acme Supply'
    notifications=client.get('/api/notifications/mine',headers=owner).json()
    assert notifications and notifications[0]['title']=='Profile updated'
    nid=notifications[0]['id']
    assert client.post(f'/api/notifications/{nid}/read',headers=other).status_code==404
    assert client.post(f'/api/notifications/{nid}/read',headers=owner).json()['read'] is True


def test_closure_revokes_session_and_cancels_pending_proposals():
    owner=registered('closingaccount2026@example.test')
    made=client.post('/api/pools',headers=owner,json={'route':'Buy Local','category_slug':'electronics-ict','product_slug':'phone-accessories',
          'destination':'Nairobi','target_kes':200000,'minimum_kes':10000}).json()['reference']
    assert client.post('/api/auth/close-account',headers=owner,json={'password':'wrongpass','confirmation':'CLOSE MY ACCOUNT'}).status_code==403
    r=client.post('/api/auth/close-account',headers=owner,json={'password':'some-long-password!2026','confirmation':'CLOSE MY ACCOUNT'})
    assert r.status_code==200,r.text
    assert client.get('/api/auth/me',headers=owner).status_code==401
    assert client.post('/api/auth/login',json={'email':'closingaccount2026@example.test','password':'some-long-password!2026'}).status_code==401
    from sqlalchemy import select
    with db.SessionLocal() as session:
        pool=session.scalar(select(models.TradePool).where(models.TradePool.reference==made))
        assert pool.status=='CANCELLED_BY_CREATOR'
        account=session.scalar(select(models.Account).where(models.Account.email=='closingaccount2026@example.test'))
        assert account.status=='CLOSED'


def test_account_closure_blocked_with_active_pool_application():
    from sqlalchemy import select
    owner=registered('closerwithmembership2026@example.test')
    poolowner=registered('ownerpoolforclose2026@example.test')
    ref=client.post('/api/pools',headers=poolowner,json={'route':'Buy Local','category_slug':'electronics-ict','product_slug':'phone-accessories',
          'destination':'Nairobi','target_kes':200000,'minimum_kes':10000}).json()['reference']
    with db.SessionLocal() as session:
        pool=session.scalar(select(models.TradePool).where(models.TradePool.reference==ref))
        pool.status='APPROVED_OPEN';session.commit()
    joined=client.post(f'/api/pools/{ref}/request-to-join',headers=owner,json={'proposed_kes':10000})
    assert joined.status_code==201,joined.text
    payload={'password':'some-long-password!2026','confirmation':'CLOSE MY ACCOUNT'}
    assert client.post('/api/auth/close-account',headers=owner,json=payload).status_code==409
    assert client.post(f'/api/pools/{ref}/withdraw',headers=owner).status_code==200
    assert client.post('/api/auth/close-account',headers=owner,json=payload).status_code==200


def test_content_requires_admin_and_is_only_published_when_approved(monkeypatch):
    import io
    from PIL import Image
    from sqlalchemy import select
    monkeypatch.setenv('ENABLE_ADMIN_CMS','true')
    admin=registered('contentadmin2026@example.test')
    member=registered('contentmember2026@example.test')
    with db.SessionLocal() as session:
        row=session.scalar(select(models.Account).where(models.Account.email=='contentadmin2026@example.test'))
        row.role='admin';session.commit()
    content={'title':'TradePool pilot update','body':'A professional marketplace content story with sufficient text.',
             'published':False,'sort_order':10}
    assert client.post('/api/admin/content/sections',headers=member,json=content).status_code==403
    assert client.post('/api/admin/content/sections',headers=admin,json=content).status_code==201
    assert not client.get('/api/content/sections').json()
    image=Image.new('RGB',(128,128),'blue');out=io.BytesIO();image.save(out,'PNG')
    upload=client.post('/api/admin/media',headers=admin,files={'file':('demo.png',out.getvalue(),'image/png')})
    assert upload.status_code==201,upload.text
    media=upload.json()['id']
    assert client.get(f'/api/media/{media}').status_code==404
    saved=client.get('/api/admin/content/sections',headers=admin).json()[0]
    update=client.put(f"/api/admin/content/sections/{saved['id']}",headers=admin,json={**content,'published':True,'media_id':media})
    assert update.status_code==200,update.text
    assert client.get('/api/content/sections').json()[0]['title']==content['title']
    assert client.get(f'/api/media/{media}').headers['content-type']=='image/png'
    assert client.delete(f"/api/admin/content/sections/{saved['id']}",headers=member).status_code==403
    assert client.delete(f"/api/admin/content/sections/{saved['id']}",headers=admin).status_code==200
    assert not client.get('/api/content/sections').json()


def test_login_throttling_of_repeated_password_guesses():
    registered('throttleaccount2026@example.test')
    for i in range(8):
        assert client.post('/api/auth/login',json={'email':'throttleaccount2026@example.test','password':'incorrect-secret'}).status_code==401
    assert client.post('/api/auth/login',json={'email':'throttleaccount2026@example.test','password':'incorrect-secret'}).status_code==429


def test_database_readiness_endpoint():
    ready=client.get('/health/ready')
    assert ready.status_code==200 and ready.json()['database']=='reachable'
    assert ready.headers.get('x-request-id')


def test_owner_can_close_nonexecuting_open_pool_and_notify_applicant():
    from sqlalchemy import select
    owner=registered('close-open-owner2026@example.test')
    applicant=registered('close-open-applicant2026@example.test')
    created=client.post('/api/pools',headers=owner,json={'route':'Buy Local','category_slug':'electronics-ict','product_slug':'phone-accessories',
        'destination':'Nairobi','target_kes':200000,'minimum_kes':10000}).json()['reference']
    with db.SessionLocal() as session:
        pool=session.scalar(select(models.TradePool).where(models.TradePool.reference==created))
        pool.status='APPROVED_OPEN';session.commit()
    assert client.post(f'/api/pools/{created}/request-to-join',headers=applicant,json={'proposed_kes':10000}).status_code==201
    assert client.post(f'/api/pools/{created}/close',headers=applicant).status_code==404
    done=client.post(f'/api/pools/{created}/close',headers=owner)
    assert done.status_code==200,done.text
    assert done.json()['status']=='CLOSED_BY_CREATOR'
    assert done.json()['notified_applicants']==1
    assert client.get(f'/api/pools/{created}').status_code==404
    membership=client.get('/api/pool-memberships/mine',headers=applicant).json()
    assert any(m['status']=='POOL_CLOSED' for m in membership)
    assert any(n['title']=='Pool closed by creator' for n in client.get('/api/notifications/mine',headers=applicant).json())

# Owner Control Centre tests: role boundaries, optimistic updates and audited operations.
def test_pool_owner_edit_and_stale_version_rejected():
    author=registered('owner-edit-'+__import__('uuid').uuid4().hex[:7]+'@example.test')
    outsider=registered('outside-'+__import__('uuid').uuid4().hex[:7]+'@example.test')
    base={'route':'Buy Local','category_slug':'electronics-ict','product_slug':'phone-accessories',
        'destination':'Nairobi','target_kes':300000,'minimum_kes':30000,'application_limit':10}
    ref=client.post('/api/pools',headers=author,json=base).json()['reference']
    assert client.get(f'/api/pools/{ref}/manage',headers=outsider).status_code==404
    assert client.patch(f'/api/pools/{ref}',headers=outsider,json={**base,'expected_revision':1}).status_code==404
    initial=client.get(f'/api/pools/{ref}/manage',headers=author).json()
    assert initial['revision']==1 and initial['can_edit']
    update=client.patch(f'/api/pools/{ref}',headers=author,json={**base,'target_kes':500000,'expected_revision':1})
    assert update.status_code==200,update.text
    assert update.json()['revision']==2
    stale=client.patch(f'/api/pools/{ref}',headers=author,json={**base,'expected_revision':1})
    assert stale.status_code==409
    assert client.get(f'/api/pools/{ref}/manage',headers=author).json()['target_kes']==500000


def test_admin_edit_reviewed_pool_suspends_publication_and_notifies_applicants():
    from sqlalchemy import select
    import uuid
    member=registered('pool-revision-owner'+uuid.uuid4().hex[:7]+'@example.test')
    applicant=registered('pool-revision-guest'+uuid.uuid4().hex[:7]+'@example.test')
    admin=registered('pool-revision-admin'+uuid.uuid4().hex[:7]+'@example.test')
    base={'route':'Buy Local','category_slug':'electronics-ict','product_slug':'phone-accessories',
        'destination':'Nairobi','target_kes':2000000,'minimum_kes':200000,'application_limit':20}
    ref=client.post('/api/pools',headers=member,json=base).json()['reference']
    with db.SessionLocal() as session:
        session.scalar(select(models.TradePool).where(models.TradePool.reference==ref)).status='APPROVED_OPEN'
        session.scalar(select(models.Account).where(models.Account.email.like('pool-revision-admin%'))).role='admin'
        session.commit()
    assert client.post(f'/api/pools/{ref}/request-to-join',headers=applicant,json={'proposed_kes':200000}).status_code==201
    assert client.patch(f'/api/pools/{ref}',headers=member,json={**base,'expected_revision':1}).status_code==403
    assert client.get('/api/admin/pools',headers=member).status_code==403
    r=client.patch(f'/api/pools/{ref}',headers=admin,json={**base,'target_kes':2400000,'expected_revision':1})
    assert r.status_code==200,r.text
    assert r.json()['status']=='PENDING_REVIEW'
    assert not [p for p in client.get('/api/pools').json() if p['reference']==ref]
    applications=client.get('/api/pool-memberships/mine',headers=applicant).json()
    assert any(p['status']=='RECONFIRM_REQUIRED' for p in applications)
    assert any('Pool terms changed'==n['title'] for n in client.get('/api/notifications/mine',headers=applicant).json())
    # Administrative list includes proposals, but does not disclose customer bank data.
    assert any(p['reference']==ref for p in client.get('/api/admin/pools',headers=admin).json())
    assert client.get('/api/admin/accounts',headers=admin).status_code==200
    assert client.get('/api/admin/audit',headers=admin).status_code==200


def test_pending_pool_admin_delete_on_behalf_and_owner_role_assignment():
    from sqlalchemy import select
    import uuid
    suffix=uuid.uuid4().hex[:8]
    user=registered('admin-remove-user'+suffix+'@example.test')
    admin=registered('admin-remove-staff'+suffix+'@example.test')
    owner=registered('admin-remove-owner'+suffix+'@example.test')
    with db.SessionLocal() as session:
        session.scalar(select(models.Account).where(models.Account.email=='admin-remove-staff'+suffix+'@example.test')).role='admin'
        session.scalar(select(models.Account).where(models.Account.email=='admin-remove-owner'+suffix+'@example.test')).role='owner'
        session.commit()
    base={'route':'Buy Local','category_slug':'electronics-ict','product_slug':'phone-accessories',
        'destination':'Nairobi','target_kes':200000,'minimum_kes':10000}
    ref=client.post('/api/pools',headers=user,json=base).json()['reference']
    assert client.delete(f'/api/pools/{ref}',headers=admin).status_code==200
    assert not any(p['reference']==ref for p in client.get('/api/pools/mine',headers=user).json())
    assert client.get('/api/admin/accounts',headers=user).status_code==403
    # Only the initial owner can grant staff permissions, and sessions are revoked on change.
    user_account=client.get('/api/auth/me',headers=user).json()['id']
    assert client.patch(f'/api/admin/accounts/{user_account}/role',headers=admin,json={'role':'admin'}).status_code==403
    outcome=client.patch(f'/api/admin/accounts/{user_account}/role',headers=owner,json={'role':'admin'})
    assert outcome.status_code==200,outcome.text
    assert client.get('/api/auth/me',headers=user).status_code==401

def test_changed_pool_members_reconfirm_after_review():
    import uuid
    from sqlalchemy import select
    suf=uuid.uuid4().hex[:8]
    creator=registered('reconfirm-creator-'+suf+'@example.test')
    member=registered('reconfirm-member-'+suf+'@example.test')
    admin=registered('reconfirm-admin-'+suf+'@example.test')
    payload={'route':'Buy Local','category_slug':'electronics-ict','product_slug':'phone-accessories',
             'destination':'Nairobi','target_kes':800000,'minimum_kes':10000,'application_limit':3}
    poolref=client.post('/api/pools',headers=creator,json=payload).json()['reference']
    with db.SessionLocal() as s:
        s.scalar(select(models.TradePool).where(models.TradePool.reference==poolref)).status='APPROVED_OPEN'
        s.scalar(select(models.Account).where(models.Account.email=='reconfirm-admin-'+suf+'@example.test')).role='admin'
        s.commit()
    assert client.post(f'/api/pools/{poolref}/request-to-join',headers=member,json={'proposed_kes':10000}).status_code==201
    assert client.patch(f'/api/pools/{poolref}',headers=admin,json={**payload,'minimum_kes':20000,'expected_revision':1}).status_code==200
    assert client.post(f'/api/pools/{poolref}/reconfirm',headers=member,json={'proposed_kes':20000}).status_code==409
    with db.SessionLocal() as s:
        s.scalar(select(models.TradePool).where(models.TradePool.reference==poolref)).status='APPROVED_OPEN'
        s.commit()
    assert client.post(f'/api/pools/{poolref}/reconfirm',headers=member,json={'proposed_kes':10000}).status_code==422
    new=client.post(f'/api/pools/{poolref}/reconfirm',headers=member,json={'proposed_kes':20000})
    assert new.status_code==200,new.text
    assert new.json()['status']=='PENDING_ELIGIBILITY'
