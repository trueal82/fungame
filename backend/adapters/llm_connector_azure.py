import logging
import os
import json
from collections import deque
from openai import AzureOpenAI, DefaultHttpxClient
from dotenv import load_dotenv
from adapters.prompts_fs import system_prompt_builder
from adapters.memory_fs import (
    get_memory_for_key,
    append_user_message_for_key,
    append_assistant_message_for_key,
    remove_last_user_message_for_key
)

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
    http_client=DefaultHttpxClient(
        verify=False
    ),
)

def build_messages(actor, memory):
    """Always prepend the system prompt to the memory messages."""
    return [{"role": "system", "content": system_prompt_builder(actor)}, *memory]


def call(actor: str, context: str, action: str, eventType: str, event_id: str):
    logger.debug(
        f"Calling Azure GPT-4 with parameters - Actor: {actor}, Context: {context}, "
        f"Action: {action}, EventType: {eventType}, Event ID: {event_id}"
    )
    memory_key = f"{actor}:{event_id}"
    append_user_message_for_key(memory_key, action)
    messages = build_messages(actor, get_memory_for_key(memory_key))
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            max_tokens=4096,
            temperature=1.0,
            messages=messages
        )
        assistant_reply = response.choices[0].message.content
        append_assistant_message_for_key(memory_key, assistant_reply)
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
            remove_last_user_message_for_key(memory_key, action)
            append_user_message_for_key(memory_key, "surprise me")
            retry_messages = build_messages(actor, get_memory_for_key(memory_key))
            try:
                response = client.chat.completions.create(
                    model="gpt-4o",
                    max_tokens=4096,
                    temperature=1.0,
                    messages=retry_messages
                )
                assistant_reply = response.choices[0].message.content
                append_assistant_message_for_key(memory_key, assistant_reply)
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
