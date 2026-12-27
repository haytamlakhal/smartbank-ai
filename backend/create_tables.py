from database import Base, engine
import models  # enregistre les 8 tables sur Base

Base.metadata.create_all(bind=engine)
print("Tables creees :", list(Base.metadata.tables.keys()))