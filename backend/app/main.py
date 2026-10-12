"""TradePool marketplace API. Financial execution, KYB and credit are NOT connected."""
from contextlib import asynccontextmanager
import os
import time
import uuid
import logging
from fastapi import FastAPI, Depends, Request
from sqlalchemy import text
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from . import db
from .models import Category
from .seed import seed_catalogue
from .marketplace import router

@asynccontextmanager
async def lifespan(app:FastAPI):
    err=None
    for _ in range(12):
        try:
            with db.SessionLocal() as session: seed_catalogue(session)
            break
        except Exception as exc:
            err=exc;time.sleep(2)
    else: raise RuntimeError(f'Database connection failed: {err}')
    yield

app=FastAPI(title='TradePool Marketplace API',version='0.2.0',lifespan=lifespan,
    description='Account and review-gated trading marketplace. No live payments or loans.')
app.add_middleware(CORSMiddleware,
    allow_origins=[x.strip() for x in os.getenv('CORS_ORIGINS','http://localhost:3000').split(',')],
    allow_credentials=False,allow_methods=['GET','POST'],allow_headers=['Content-Type','Authorization'])
app.include_router(router)
logger=logging.getLogger('tradepool.requests')

@app.middleware('http')
async def request_tracking(request:Request, call_next):
    started=time.monotonic()
    request_id=uuid.uuid4().hex[:16]
    try:
        response=await call_next(request)
    except Exception:
        logger.exception('request_failure id=%s method=%s path=%s',request_id,request.method,request.url.path)
        raise
    response.headers['X-Request-ID']=request_id
    logger.info('request_complete id=%s method=%s path=%s status=%d duration_ms=%d',
        request_id,request.method,request.url.path,response.status_code,int((time.monotonic()-started)*1000))
    return response

@app.get('/health/ready')
def readiness():
    try:
        with db.SessionLocal() as session:session.execute(text('SELECT 1'))
        return {'ready':True,'database':'reachable','bank_integrations':False}
    except Exception:
        from fastapi import HTTPException
        raise HTTPException(503,'Database connection unavailable')


@app.get('/health')
def health():return {'status':'ok','marketplace':True,'bank_integrations':False}

@app.get('/api/catalogue')
def catalogue(session:Session=Depends(db.get_db)):
    categories=session.scalars(select(Category).options(selectinload(Category.products)).order_by(Category.sort_order)).all()
    return {'categories':[{'slug':c.slug,'name':c.name,'icon':c.icon,'regulated':c.regulated,'description':c.description,
        'products':[{'slug':p.slug,'name':p.name,'unit':p.unit,'specifications':p.specifications} for p in c.products]}
        for c in categories]}
