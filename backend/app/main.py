from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.routers import chat, companies, health, market, news, screener, stocks, universe
settings=get_settings()
app=FastAPI(title=settings.app_name,description="MarketMind API for US, China and India market discovery, quotes, news and screening.",version="0.2.0")
app.add_middleware(CORSMiddleware,allow_origins=settings.allowed_origins,allow_origin_regex=r"https://.*\\.app\\.github\\.dev",allow_credentials=False,allow_methods=["*"],allow_headers=["*"])
app.include_router(health.router)
app.include_router(market.router,prefix="/api")
app.include_router(stocks.router,prefix="/api")
app.include_router(universe.router,prefix="/api")
app.include_router(news.router,prefix="/api")
app.include_router(chat.router,prefix="/api")
app.include_router(screener.router,prefix="/api")
app.include_router(companies.router,prefix="/api")
@app.get("/",tags=["root"])
def root():
    return {"name":settings.app_name,"status":"running","docs":"/docs"}
