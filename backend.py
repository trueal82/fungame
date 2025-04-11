from fastapi import FastAPI, Request, UploadFile
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from enum import Enum
import uuid
import io
from dotenv import load_dotenv
import os
import logging
from datetime import datetime

# ----- Load Environment Variables -----
load_dotenv(dotenv_path="backend.env")
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "9999"))

# Directory to store uploaded audio files
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploaded_audio")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ----- Logging Setup -----
logging.basicConfig(level=logging.DEBUG, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# ----- FastAPI Setup -----
fastapi_app = FastAPI(title="NiceGUI Event API", version="1.0.0")

# ----- CORS Setup -----
fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:3000")],  # Allow frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----- Event Types -----
class EventType(str, Enum):
    USER_INPUT = "userInput"
    GAME_EVENT = "gameEvent"

# ----- Internal Function Mapping -----
def handle_game_event(event_id: str, data: dict) -> bytes:
    logger.debug(f"Handling game event with ID: {event_id}, data: {data}")
    action = data.get("action")
    response = f"AUDIO_STREAM_{action.upper()}".encode()
    logger.debug(f"Generated response for game event: {response}")
    return response

def handle_user_input(event_id: str, data: dict) -> bytes:
    logger.debug(f"Handling user input event with ID: {event_id}, data: {data}")
    response = b"FAKE_AUDIO_STREAM_USER_INPUT"
    logger.debug(f"Generated response for user input: {response}")
    return response

# ----- FastAPI Endpoint -----
@fastapi_app.post("/event")
async def event_endpoint(request: Request):
    logger.info("Received event request")
    payload = await request.json()
    logger.debug(f"Request payload: {payload}")
    event_type = payload.get("type")
    data = payload.get("data", {})
    actor = data.get("actor", "Unknown")  # Default to "Unknown" if not provided
    context = data.get("context", "Unknown")  # Default to "Unknown" if not provided
    event_id = str(uuid.uuid4())
    logger.info(f"Generated event ID: {event_id}")
    logger.debug(f"Actor: {actor}, Context: {context}")

    if event_type == EventType.USER_INPUT:
        logger.info("Processing user input event")
        audio_bytes = handle_user_input(event_id, data)
    elif event_type == EventType.GAME_EVENT:
        logger.info("Processing game event")
        audio_bytes = handle_game_event(event_id, data)
    else:
        logger.error(f"Invalid event type: {event_type}")
        return {"status": "error", "message": "Invalid event type"}

    logger.info(f"Successfully processed event with ID: {event_id}")
    audio_stream = io.BytesIO(audio_bytes)
    return StreamingResponse(audio_stream, media_type="audio/wav")

# ----- Upload Endpoint for Voice Recording -----
@fastapi_app.post("/_nicegui/upload_voice")
async def upload_voice(file: UploadFile):
    logger.info("Received voice upload request")
    voice_content = await file.read() or b""
    logger.debug(f"Received voice file content of size: {len(voice_content)} bytes")

    # Generate a unique filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"voice_{timestamp}.wav"
    file_path = os.path.join(UPLOAD_DIR, filename)

    # Write the audio content to disk
    with open(file_path, "wb") as audio_file:
        audio_file.write(voice_content)
    logger.info(f"Saved voice file to: {file_path}")

    return {"status": "uploaded", "file_path": file_path}

if __name__ == "__main__":
    logger.info(f"Starting backend server on {HOST}:{PORT}")
    import uvicorn
    uvicorn.run(fastapi_app, host=HOST, port=PORT)
