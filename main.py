from fastapi import FastAPI
from app.database.connection import engine, Base
from app.routers import operators, sources, contacts, leads

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Mini CRM",
    description="Lead distribution system between operators from different sources",
    version="1.0.0"
)

# Include routers
app.include_router(operators.router, prefix="/api/operators", tags=["operators"])
app.include_router(sources.router, prefix="/api/sources", tags=["sources"])
app.include_router(contacts.router, prefix="/api/contacts", tags=["contacts"])
app.include_router(leads.router, prefix="/api/leads", tags=["leads"])

@app.get("/")
def read_root():
    return {"message": "Mini CRM API", "version": "1.0.0"}
