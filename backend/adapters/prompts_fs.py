import os
import json
from dotenv import load_dotenv
from adapters.actors import actor_details

# Load environment variables from backend.env
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', 'backend.env'))

ADDITIONAL_PROMPTS_FILE = os.getenv("ADDITIONAL_PROMPTS_FILE")

def system_prompt_builder(actor_name: str, additional_prompts_file: str = None) -> str:
    prompts_file = additional_prompts_file or ADDITIONAL_PROMPTS_FILE
    if not prompts_file:
        raise ValueError("The path to the additional prompts file is not set in the environment.")
    actor = actor_details(actor_name)
    if not actor or "system_prompt" not in actor:
        raise ValueError(f"Actor '{actor_name}' not found or missing 'system_prompt'.")
    actor_prompts = actor["system_prompt"]
    if not isinstance(actor_prompts, list):
        raise ValueError("Actor's system_prompt must be a list of strings.")
    try:
        with open(prompts_file, "r", encoding="utf-8") as file:
            additional_prompts = json.load(file)
            if not isinstance(additional_prompts, list):
                raise ValueError("Invalid format in additional prompts file. Expected a list of strings.")
    except Exception as e:
        raise ValueError(f"Error reading additional prompts file: {e}") from e
    return "\n".join(actor_prompts) + "\n" + "\n".join(additional_prompts)
