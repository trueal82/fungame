from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI, Request

from dotenv import load_dotenv
import os
import logging
from datetime import datetime
import json

import handler.event as event_handler
import handler.actor as actor_handler
import handler.system_prompt as system_prompt_handler



# ----- Load Environment Variables -----
load_dotenv(dotenv_path="backend.env")
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "9999"))


# Directory to store uploaded audio files
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploaded_audio")
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ----- Logging Setup -----
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] [%(module)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

# ----- FastAPI Setup -----
fastapi_app = FastAPI(title="Fun Game Event API", version="1.0.0")

# ----- CORS Setup -----
fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:3000")],  # Allow frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----- Static Files Setup -----
RES_DIR = os.path.join(os.getcwd(), "res")
if not os.path.exists(RES_DIR):
    os.makedirs(RES_DIR)

fastapi_app.mount("/res", StaticFiles(directory=RES_DIR), name="res")

# ----- FastAPI Endpoint -----
@fastapi_app.post("/event")
async def event_endpoint(request: Request):
    return event_handler.event_post(request)


# ----- Actor List Endpoint -----
@fastapi_app.get("/actor")
async def get_actors():
    return actor_handler.actor_get()

# ----- System Prompt Endpoints -----
@fastapi_app.get("/system_prompt")
async def get_system_prompt():
    return system_prompt_handler.system_prompt_get()

@fastapi_app.post("/system_prompt")
async def set_system_prompt(request: Request):
   return system_prompt_handler.system_prompt_post(request)

# ----- Actor Prompt Endpoints -----
@fastapi_app.get("/actor_prompt")
async def get_actor_prompt():
    return actor_handler.actor_prompt_get()

@fastapi_app.post("/actor_prompt")
async def set_actor_prompt(request: Request):
    return actor_handler.actor_prompt_post(request)

if __name__ == "__main__":
    logger.info("Starting backend server on %s:%d", HOST, PORT)
    import uvicorn
    uvicorn.run(
        "backend:fastapi_app",
        host=HOST,
        port=PORT,
        reload=True  # Enable hot reloading
    )
