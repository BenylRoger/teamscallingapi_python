import logging
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from routers.call_router import router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s"
)

app = FastAPI(title="Teams Call API")

app.mount("/audio", StaticFiles(directory="static/audio"), name="audio")
app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
