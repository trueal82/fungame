import logging
import os
import json
from collections import deque
from openai import AzureOpenAI
from dotenv import load_dotenv
from adapters.actors import actor_details

# --- Environment and Logging Setup ---
load_dotenv(dotenv_path="backend.env")

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] [%(module)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

# --- Azure OpenAI Setup ---
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION")
ADDITIONAL_PROMPTS_FILE = os.getenv("ADDITIONAL_PROMPTS_FILE")

if not AZURE_OPENAI_API_KEY or not AZURE_OPENAI_ENDPOINT or not AZURE_OPENAI_API_VERSION:
    raise ValueError("Azure OpenAI credentials are not properly set in backend.env")

client = AzureOpenAI(
    api_version=AZURE_OPENAI_API_VERSION,
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
    api_key=AZURE_OPENAI_API_KEY,
)

MEMORY_FILE = "chat_memory.json"
MAX_MESSAGES = 10

# --- Utility Functions ---
def load_memory():
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return {
                    key: deque(value, maxlen=MAX_MESSAGES)
                    for key, value in data.items()
                }
        except Exception as e:
            logger.error(f"Failed to load memory file: {e}")
    return {}

def save_memory(memory):
    try:
        serializable = {key: list(messages) for key, messages in memory.items()}
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(serializable, f, indent=2)
    except Exception as e:
        logger.error(f"Failed to save memory file: {e}")

def system_prompt_builder(actor_name: str) -> str:
    if not ADDITIONAL_PROMPTS_FILE:
        raise ValueError("The path to the additional prompts file is not set in the environment.")
    actor = actor_details(actor_name)
    if not actor or "system_prompt" not in actor:
        raise ValueError(f"Actor '{actor_name}' not found or missing 'system_prompt'.")
    actor_prompts = actor["system_prompt"]
    if not isinstance(actor_prompts, list):
        raise ValueError("Actor's system_prompt must be a list of strings.")
    try:
        with open(ADDITIONAL_PROMPTS_FILE, "r", encoding="utf-8") as file:
            additional_prompts = json.load(file)
            if not isinstance(additional_prompts, list):
                raise ValueError("Invalid format in additional prompts file. Expected a list of strings.")
    except Exception as e:
        raise ValueError(f"Error reading additional prompts file: {e}")
    return "\n".join(actor_prompts) + "\n" + "\n".join(additional_prompts)

def trim_memory(memory_deque):
    while len(memory_deque) > MAX_MESSAGES:
        memory_deque.popleft()

def build_messages(actor, memory):
    """Always prepend the system prompt to the memory messages."""
    return [{"role": "system", "content": system_prompt_builder(actor)}, *list(memory)]

def append_user_message(memory, content):
    memory.append({"role": "user", "content": content})
    trim_memory(memory)

def append_assistant_message(memory, content):
    memory.append({"role": "assistant", "content": content})
    trim_memory(memory)

def remove_last_user_message(memory, content):
    if memory and memory[-1]["role"] == "user" and memory[-1]["content"] == content:
        memory.pop()

def call(actor: str, context: str, action: str, eventType: str, event_id: str):
    logger.debug(
        f"Calling Azure GPT-4 with parameters - Actor: {actor}, Context: {context}, "
        f"Action: {action}, EventType: {eventType}, Event ID: {event_id}"
    )
    memory_key = f"{actor}:{event_id}"
    memory = load_memory()
    # Remove any system prompt from memory (should never be stored)
    memory[memory_key] = deque([msg for msg in memory.get(memory_key, deque()) if msg.get("role") != "system"], maxlen=MAX_MESSAGES)
    append_user_message(memory[memory_key], action)
    messages = build_messages(actor, memory[memory_key])
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            max_tokens=4096,
            temperature=1.0,
            messages=messages
        )
        assistant_reply = response.choices[0].message.content
        append_assistant_message(memory[memory_key], assistant_reply)
        save_memory(memory)
        llm_response = {
            "llm_text_response": assistant_reply,
            "llm_sentiment": "positive" if eventType == "userInput" else "neutral"
        }
        logger.debug(f"LLM Response: {llm_response}")
        return {
            "actor": actor,
            "context": context,
            "action": action,
            "eventType": eventType,
            "event_id": event_id,
            "llm_response": llm_response
        }
    except Exception as e:
        logger.error(f"Error calling Azure GPT-4: {e}")
        if hasattr(e, 'status_code') and e.status_code == 400 or '400' in str(e):
            logger.warning("Received 400 error from Azure LLM, retrying with action='surprise me'")
            remove_last_user_message(memory[memory_key], action)
            append_user_message(memory[memory_key], "surprise me")
            retry_messages = build_messages(actor, memory[memory_key])
            try:
                response = client.chat.completions.create(
                    model="gpt-4o",
                    max_tokens=4096,
                    temperature=1.0,
                    messages=retry_messages
                )
                assistant_reply = response.choices[0].message.content
                append_assistant_message(memory[memory_key], assistant_reply)
                save_memory(memory)
                llm_response = {
                    "llm_text_response": assistant_reply,
                    "llm_sentiment": "positive" if eventType == "userInput" else "neutral"
                }
                logger.debug(f"LLM Response (surprise me): {llm_response}")
                return {
                    "actor": actor,
                    "context": context,
                    "action": "surprise me",
                    "eventType": eventType,
                    "event_id": event_id,
                    "llm_response": llm_response
                }
            except Exception as e2:
                logger.error(f"Retry with 'surprise me' also failed: {e2}")
                return {
                    "actor": actor,
                    "context": context,
                    "action": "surprise me",
                    "eventType": eventType,
                    "event_id": event_id,
                    "error": str(e2)
                }
        return {
            "actor": actor,
            "context": context,
            "action": action,
            "eventType": eventType,
            "event_id": event_id,
            "error": str(e)
        }
