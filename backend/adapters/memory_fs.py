import os
import json
from collections import deque
import logging
from dotenv import load_dotenv

# Load environment variables from backend.env
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', 'backend.env'))

MEMORY_FILE = os.getenv("MEMORY_FILE", "chat_memory.json")
MAX_MESSAGES = int(os.getenv("MAX_MESSAGES", 10))
logger = logging.getLogger(__name__)

# Internal memory object
_memory = None

def _ensure_memory_loaded():
    global _memory
    if _memory is None:
        if os.path.exists(MEMORY_FILE):
            try:
                with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    _memory = {
                        key: deque(value, maxlen=MAX_MESSAGES)
                        for key, value in data.items()
                    }
            except Exception as e:
                logger.error("Failed to load memory file: %s", e)
                _memory = {}
        else:
            _memory = {}

def _save_memory():
    global _memory
    try:
        serializable = {key: list(messages) for key, messages in _memory.items()}
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(serializable, f, indent=2)
    except Exception as e:
        logger.error("Failed to save memory file: %s", e)

def get_memory_for_key(key):
    _ensure_memory_loaded()
    if key not in _memory:
        _memory[key] = deque(maxlen=MAX_MESSAGES)
    return list(_memory[key])

def append_user_message_for_key(key, content):
    _ensure_memory_loaded()
    _memory.setdefault(key, deque(maxlen=MAX_MESSAGES))
    _memory[key].append({"role": "user", "content": content})
    while len(_memory[key]) > MAX_MESSAGES:
        _memory[key].popleft()
    _save_memory()

def append_assistant_message_for_key(key, content):
    _ensure_memory_loaded()
    _memory.setdefault(key, deque(maxlen=MAX_MESSAGES))
    _memory[key].append({"role": "assistant", "content": content})
    while len(_memory[key]) > MAX_MESSAGES:
        _memory[key].popleft()
    _save_memory()

def remove_last_user_message_for_key(key, content):
    _ensure_memory_loaded()
    if key in _memory and _memory[key]:
        if _memory[key][-1]["role"] == "user" and _memory[key][-1]["content"] == content:
            _memory[key].pop()
            _save_memory()

def clear_memory():
    global _memory
    _memory = {}
    _save_memory()
