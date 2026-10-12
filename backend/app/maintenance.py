"""Conservative housekeeping for ephemeral security events and expired sessions.
Run from a trusted scheduled worker after retention approval; never run implicitly at startup.
"""
from datetime import datetime, timedelta, timezone
import os
from sqlalchemy import delete
from .db import SessionLocal
from .models import AuthAttempt, AuthSession, Notification

def main():
    now=datetime.now(timezone.utc)
    read_days=int(os.getenv('READ_NOTIFICATION_RETENTION_DAYS','90'))
    if not 7<=read_days<=3650:raise SystemExit('Unsafe read-notification retention configuration')
    with SessionLocal() as db:
        attempts=db.execute(delete(AuthAttempt).where(AuthAttempt.created_at<now-timedelta(days=2))).rowcount
        sessions=db.execute(delete(AuthSession).where(AuthSession.expires_at<now)).rowcount
        old_read=db.execute(delete(Notification).where(Notification.read==True, Notification.created_at<now-timedelta(days=read_days))).rowcount
        db.commit()
    print(f'Expired event cleanup: attempts={attempts}, sessions={sessions}, read_notifications={old_read}')

if __name__=='__main__':main()
