# app/db/base.py
from ..services.auth.models import User, VerificationCode
from ..db.session import Base
Base.metadata.create_all(bind=engine)