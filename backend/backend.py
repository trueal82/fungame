from fastapi import FastAPI, Request, UploadFile, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from enum import Enum
import uuid
import io
from dotenv import load_dotenv
import os
import logging
from datetime import datetime
import json
import adapters.llm_connector_azure as llm  # Import the LLM connector module
import adapters.actors as actors  # Import the actors module in this style, so we can replace it later on

# ----- Load Environment Variables -----
load_dotenv(dotenv_path="backend.env")
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "9999"))

# Directory to store uploaded audio files
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploaded_audio")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Path to additional prompts file
ADDITIONAL_PROMPTS_FILE = os.getenv("ADDITIONAL_PROMPTS_FILE")

# Path to actors file
ACTORS_FILE = os.getenv("ACTORS_FILE", "./adapters/actors.json")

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

# ----- Event Types -----
class EventType(str, Enum):
    USER_INPUT = "userInput"
    GAME_EVENT = "gameEvent"

# ----- FastAPI Endpoint -----
@fastapi_app.post("/event")
async def event_endpoint(request: Request):
    logger.info("Received event request")
    payload = await request.json()
    logger.debug("Request payload:\n%s", json.dumps(payload, indent=4))

    event_type = payload.get("type")
    data = payload.get("data", {})
    following_event_id = payload.get("following_event_id")  # New field
    actor = data.get("actor", "Unknown")
    context = data.get("context", "Unknown")
    action = data.get("action", "Unknown")
    
    event_id = payload.get("following_event_id", str(uuid.uuid4()))  # Generate a new event ID if not provided

    logger.info("Generated event ID: %s", event_id)
    logger.debug(
        "Event Details:\n%s",
        json.dumps({
            "Actor": actor,
            "Context": context,
            "Action": action,
            "EventType": event_type,
            "Following Event ID": following_event_id,
            "Event ID": event_id
        }, indent=4)
    )

    if event_type not in [EventType.USER_INPUT, EventType.GAME_EVENT]:
        logger.error("Invalid event type: %s", event_type)
        return {"status": "error", "message": "Invalid event type"}

    # Call the LLM connector
    llm_result = llm.call(actor=actor, context=context, action=action, eventType=event_type, event_id=event_id)
    logger.debug("LLM Result:\n%s", json.dumps(llm_result, indent=4))

    return {
        "status": "success",
        "event_id": event_id,
        "llm_result": llm_result
    }

# ----- Upload Endpoint for Voice Recording -----
@fastapi_app.post("/upload_voice")
async def upload_voice(file: UploadFile):
    logger.info("Received voice upload request")
    voice_content = await file.read() or b""
    logger.debug("Received voice file content of size: %d bytes", len(voice_content))

    # Generate a unique filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = "voice_%s.wav" % timestamp
    file_path = os.path.join(UPLOAD_DIR, filename)

    # Write the audio content to disk
    with open(file_path, "wb") as audio_file:
        audio_file.write(voice_content)
    logger.info("Saved voice file to: %s", file_path)

    return {"status": "uploaded", "file_path": file_path}

# ----- Actor List Endpoint -----
@fastapi_app.get("/actor")
async def get_actors():
    logger.info("Fetching list of actors")
    actor_data = actors.list_all_actors()  # Fetch actor names and image URLs from the actors module
    logger.debug("Available actors: %s", actor_data)
    return {"actors": actor_data}

# ----- System Prompt Endpoints -----
@fastapi_app.get("/system_prompt")
async def get_system_prompt():
    if not ADDITIONAL_PROMPTS_FILE or not os.path.exists(ADDITIONAL_PROMPTS_FILE):
        raise HTTPException(status_code=404, detail="Additional prompts file not found.")
    try:
        with open(ADDITIONAL_PROMPTS_FILE, "r", encoding="utf-8") as f:
            prompts = json.load(f)
        return {"prompts": prompts}
    except Exception as e:
        logger.error(f"Failed to read additional prompts: {e}")
        raise HTTPException(status_code=500, detail="Failed to read additional prompts.")

@fastapi_app.post("/system_prompt")
async def set_system_prompt(request: Request):
    if not ADDITIONAL_PROMPTS_FILE:
        raise HTTPException(status_code=500, detail="Additional prompts file path not set.")
    try:
        data = await request.json()
        prompts = data.get("prompts")
        if not isinstance(prompts, list):
            raise HTTPException(status_code=400, detail="Prompts must be a list.")
        with open(ADDITIONAL_PROMPTS_FILE, "w", encoding="utf-8") as f:
            json.dump(prompts, f, indent=2)
        return {"status": "success"}
    except Exception as e:
        logger.error(f"Failed to write additional prompts: {e}")
        raise HTTPException(status_code=500, detail="Failed to write additional prompts.")

# ----- Actor Prompt Endpoints -----
@fastapi_app.get("/actor_prompt")
async def get_actor_prompt():
    if not ACTORS_FILE or not os.path.exists(ACTORS_FILE):
        raise HTTPException(status_code=404, detail="Actors file not found.")
    try:
        with open(ACTORS_FILE, "r", encoding="utf-8") as f:
            actors_data = json.load(f)
        return {"actors": actors_data}
    except Exception as e:
        logger.error(f"Failed to read actors file: {e}")
        raise HTTPException(status_code=500, detail="Failed to read actors file.")

@fastapi_app.post("/actor_prompt")
async def set_actor_prompt(request: Request):
    if not ACTORS_FILE:
        raise HTTPException(status_code=500, detail="Actors file path not set.")
    try:
        data = await request.json()
        actors_data = data.get("actors")
        if not isinstance(actors_data, list):
            raise HTTPException(status_code=400, detail="Actors data must be a list.")
        with open(ACTORS_FILE, "w", encoding="utf-8") as f:
            json.dump(actors_data, f, indent=2)
        return {"status": "success"}
    except Exception as e:
        logger.error(f"Failed to write actors file: {e}")
        raise HTTPException(status_code=500, detail="Failed to write actors file.")

if __name__ == "__main__":
    logger.info("Starting backend server on %s:%d", HOST, PORT)
    import uvicorn
    uvicorn.run(
        "backend:fastapi_app",
        host=HOST,
        port=PORT,
        reload=True  # Enable hot reloading
    )
