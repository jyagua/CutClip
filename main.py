from fastapi import FastAPI
from routers import trending, download, cuts, pipeline

app = FastAPI(
    title="Video Cut API",
    description="Download YouTube videos and generate AI-powered cuts using Gemini",
    version="1.0.0",
)

app.include_router(trending.router, tags=["Trending"])
app.include_router(download.router, tags=["Download"])
app.include_router(cuts.router, tags=["Cuts"])
app.include_router(pipeline.router, tags=["Pipeline"])


@app.get("/")
async def root():
    return {"message": "Video Cut API is running", "docs": "/docs"}
