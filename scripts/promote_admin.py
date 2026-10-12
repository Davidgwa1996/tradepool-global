"""Local operator tool; manually grant administrator role to an existing account.

Run only in a controlled, non-public environment and verify the operator first.
"""
import argparse
from sqlalchemy import select
from app.db import SessionLocal
from app.models import Account
p=argparse.ArgumentParser();p.add_argument('email');p.add_argument('--confirm',action='store_true');args=p.parse_args()
if not args.confirm:raise SystemExit('Add --confirm after verifying operator identity.')
with SessionLocal() as db:
    acc=db.scalar(select(Account).where(Account.email==args.email.strip().lower()))
    if not acc:raise SystemExit('Account not found.')
    acc.role='admin';db.commit()
    print('Admin role assigned to:',acc.email,'; only safe in controlled test environments.')
