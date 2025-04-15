import logging
import os
import json
from collections import deque
from openai import AzureOpenAI
from dotenv import load_dotenv
from adapters.actors import actor_details

# Load environment variables
load_dotenv(dotenv_path="backend.env")

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] [%(module)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

# Azure credentials
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION")
ADDITIONAL_PROMPTS_FILE = os.getenv("ADDITIONAL_PROMPTS_FILE")

logger.debug(f"AZURE_OPENAI_API_KEY: {AZURE_OPENAI_API_KEY}")
logger.debug(f"AZURE_OPENAI_ENDPOINT: {AZURE_OPENAI_ENDPOINT}")
logger.debug(f"AZURE_OPENAI_API_VERSION: {AZURE_OPENAI_API_VERSION}")
logger.debug(f"ADDITIONAL_PROMPTS_FILE: {ADDITIONAL_PROMPTS_FILE}")

if not AZURE_OPENAI_API_KEY or not AZURE_OPENAI_ENDPOINT or not AZURE_OPENAI_API_VERSION:
    raise ValueError("Azure OpenAI credentials are not properly set in backend.env")

# Azure OpenAI client
client = AzureOpenAI(
    api_version=AZURE_OPENAI_API_VERSION,
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
    api_key=AZURE_OPENAI_API_KEY,
)

# Chat memory file path and size
MEMORY_FILE = "chat_memory.json"
MAX_MESSAGES = 10


def load_memory():
    """Load chat memory from disk."""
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
    """Save chat memory to disk."""
    try:
        serializable = {key: list(messages) for key, messages in memory.items()}
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(serializable, f, indent=2)
    except Exception as e:
        logger.error(f"Failed to save memory file: {e}")


def system_prompt_builder(actor_name: str) -> str:
    """
    Builds the system prompt by combining actor-specific details and additional prompts from a JSON file.
    """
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

    combined_prompt = "\n".join(actor_prompts) + "\n" + "\n".join(additional_prompts)
    return combined_prompt


def call(actor: str, context: str, action: str, eventType: str, event_id: str):
    """
    Calls Azure-hosted GPT-4o model and returns a response, using local file-based chat memory.

    Parameters:
        actor (str): The actor triggering the event.
        context (str): The context of the event.
        action (str): The action performed.
        eventType (str): The type of event (e.g., userInput, gameEvent).
        event_id (str): The unique identifier for the event.

    Returns:
        dict: Response details including LLM output.
    """
    logger.debug(
        f"Calling Azure GPT-4 with parameters - Actor: {actor}, Context: {context}, "
        f"Action: {action}, EventType: {eventType}, Event ID: {event_id}"
    )

    memory_key = f"{actor}:{event_id}"
    memory = load_memory()

    # Initialize conversation if first message
    if memory_key not in memory:
        memory[memory_key] = deque(maxlen=MAX_MESSAGES)
        memory[memory_key].append({
            "role": "system",
            "content": system_prompt_builder(actor)
        })

    # Add user's message
    memory[memory_key].append({
        "role": "user",
        "content": action
    })

    messages = list(memory[memory_key])

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            max_tokens=4096,
            temperature=1.0,
            messages=messages
        )

        assistant_reply = response.choices[0].message.content

        # Add assistant's reply
        memory[memory_key].append({
            "role": "assistant",
            "content": assistant_reply
        })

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
        return {
            "actor": actor,
            "context": context,
            "action": action,
            "eventType": eventType,
            "event_id": event_id,
            "error": str(e)
        }
