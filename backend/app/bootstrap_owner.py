"""One-time trusted server-side owner bootstrap. Never expose as a public API route."""
import argparse
import sys
from sqlalchemy import select
from .db import SessionLocal
from .models import Account, AuditEvent, AuthSession


def main():
    parser=argparse.ArgumentParser(description='Assign the first owner from an existing verified operator shell.')
    parser.add_argument('--email',required=True,help='Email of EXISTING registered account')
    parser.add_argument('--confirm',required=True,help='Type SET-FIRST-OWNER to acknowledge local operator action')
    args=parser.parse_args()
    if args.confirm!='SET-FIRST-OWNER':parser.error('Explicit confirmation required')
    with SessionLocal() as db:
        if db.scalar(select(Account.id).where(Account.role=='owner')):
            print('An owner exists. Refusing owner replacement.');return 2
        account=db.scalar(select(Account).where(Account.email==args.email.strip().lower(),Account.status=='ACTIVE'))
        if account is None:
            print('Active registered account not found');return 3
        account.role='owner'
        db.query(AuthSession).filter(AuthSession.account_id==account.id).delete(synchronize_session=False)
        db.add(AuditEvent(actor_id=account.id,action='initial_owner_assigned_via_operator_shell',target=str(account.id)))
        db.commit()
        print('Initial owner role assigned; old sessions revoked. Please sign in again.')
        return 0

if __name__=='__main__':sys.exit(main())
