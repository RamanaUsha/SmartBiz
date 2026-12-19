from app.database import engine, Base
from app.models.customer_db import CustomerDB
from app.models.audit_log_db import AuditLogDB
from app.models.user_db import UserDB
from app.models.analytics_history_db import AnalyticsHistoryDB

def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


if __name__ == "__main__":
    create_tables()
