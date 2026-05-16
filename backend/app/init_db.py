from app.db import Base, engine
from app.models import *  # ✅ Ensures both User and QRRecord are registered

print("Creating database tables...")
Base.metadata.create_all(bind=engine)
print("Done.")


