from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import auth, bars, reviews, congestion, wishlists

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(bars.router, prefix="/bars", tags=["bars"])
app.include_router(reviews.router, prefix="", tags=["reviews"])   # /bars/{id}/reviews + /reviews/{id}/report
app.include_router(congestion.router, prefix="/bars", tags=["congestion"])
app.include_router(wishlists.router, prefix="/wishlists", tags=["wishlists"])


@app.get("/health")
async def health_check():
    return {"status": "ok", "version": settings.APP_VERSION}
