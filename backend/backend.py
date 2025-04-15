from fastapi import FastAPI, Request, UploadFile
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

if __name__ == "__main__":
    logger.info("Starting backend server on %s:%d", HOST, PORT)
    import uvicorn
    uvicorn.run(
        "backend:fastapi_app",
        host=HOST,
        port=PORT,
        reload=True  # Enable hot reloading
    )
