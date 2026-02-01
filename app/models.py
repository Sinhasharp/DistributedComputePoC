from sqlalchemy import Column, Integer, String, Boolean
from app.core.db import Base

class JobConfig(Base):
    __tablename__ = "job_configs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    value = Column(Integer)
    is_active = Column(Boolean, default=True)
