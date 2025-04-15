import logging
import os
import json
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

# Load Azure OpenAI credentials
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

client = AzureOpenAI(
    api_version=AZURE_OPENAI_API_VERSION,
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
    api_key=AZURE_OPENAI_API_KEY,
)

def system_prompt_builder(actor_name: str) -> str:
    """
    Builds the system prompt by combining actor-specific details and additional prompts from a JSON file.

    Parameters:
        actor_name (str): The name of the actor.

    Returns:
        str: The combined system prompt.
    """
    if not ADDITIONAL_PROMPTS_FILE:
        raise ValueError("The path to the additional prompts file is not set in the environment.")

    # Fetch actor details
    actor = actor_details(actor_name)
    if not actor or "system_prompt" not in actor:
        raise ValueError(f"Actor '{actor_name}' not found or missing 'system_prompt'.")

    # Ensure actor's system_prompt is a list of strings
    actor_prompts = actor["system_prompt"]
    if not isinstance(actor_prompts, list):
        raise ValueError("Actor's system_prompt must be a list of strings.")

    # Read additional prompts from the JSON file
    try:
        with open(ADDITIONAL_PROMPTS_FILE, "r") as file:
            additional_prompts = json.load(file)
            if not isinstance(additional_prompts, list):
                raise ValueError("Invalid format in additional prompts file. Expected a list of strings.")
    except Exception as e:
        raise ValueError(f"Error reading additional prompts file: {e}")

    # Combine actor's system prompt with additional prompts
    combined_prompt = "\n".join(actor_prompts) + "\n" + "\n".join(additional_prompts)
    return combined_prompt

def call(actor: str, context: str, action: str, eventType: str):
    """
    Calls Azure-hosted GPT-4 model and returns a response.

    Parameters:
        actor (str): The actor triggering the event.
        context (str): The context of the event.
        action (str): The action performed.
        eventType (str): The type of event (e.g., userInput, gameEvent).

    Returns:
        dict: A dictionary containing the input parameters and the LLM response.
    """
    logger.debug(
        f"Calling Azure GPT-4 with parameters - Actor: {actor}, Context: {context}, "
        f"Action: {action}, EventType: {eventType}"
    )
    messages=[
                {"role": "system", "content": system_prompt_builder(actor)},
                {"role": "user", "content": action}
            ]
    logger.debug(f"Messages for LLM: {json.dumps(messages, indent=4)}")
    try:
        response = client.chat.completions.create(
            max_tokens=4096,
            temperature=1.0,
            top_p=1.0,
            model="gpt-4o",
            messages=messages
            )
       
        return {
            "actor": actor,
            "context": context,
            "action": action,
            "eventType": eventType,
            "llm_response": { 
                "llm_text_response": response.choices[0].message.content,
                "llm_sentiment": "positive" if eventType == "userInput" else "neutral"
            }
        }
        
    except Exception as e:
        logger.error(f"Error calling Azure GPT-4: {e}")
        return {
            "actor": actor,
            "context": context,
            "action": action,
            "eventType": eventType,
            "error": str(e)
        }