import os
import json
from dotenv import load_dotenv
import logging
from adapter.actors.actors_fs import actor_details

# Load environment variables from backend.env
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', 'backend.env'))

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] [%(module)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)


SYSTEM_PROMPTS_FILE = os.getenv("SYSTEM_PROMPTS_FILE", "./adapter/system_prompt/system_prompts.json")

def system_prompt_builder(actor_name: str) -> str:
    if not SYSTEM_PROMPTS_FILE:
        raise ValueError("The path to the additional prompts file is not set in the environment.")
    actor = actor_details(actor_name)
    if not actor or "system_prompt" not in actor:
        raise ValueError(f"Actor '{actor_name}' not found or missing 'system_prompt'.")
    actor_prompts = actor["system_prompt"]
    if not isinstance(actor_prompts, list):
        raise ValueError("Actor's system_prompt must be a list of strings.")
    try:
        with open(SYSTEM_PROMPTS_FILE, "r", encoding="utf-8") as file:
            additional_prompts = json.load(file)
            if not isinstance(additional_prompts, list):
                raise ValueError("Invalid format in additional prompts file. Expected a list of strings.")
    except Exception as e:
        raise ValueError(f"Error reading additional prompts file: {e}") from e
    return "\n".join(actor_prompts) + "\n" + "\n".join(additional_prompts)


def get_system_prompts():
    try:
        with open(SYSTEM_PROMPTS_FILE, "r", encoding="utf-8") as f:
            prompts = json.load(f)
        return {"prompts": prompts}
    except Exception as e:
        logger.error(f"Failed to read additional prompts: {e}")
        raise e

async def post_system_prompts(request):
    if not SYSTEM_PROMPTS_FILE:
        raise EnvironmentError("The path to the additional prompts file is not set in the environment.")
    try:
        data = await request.json()
        prompts = data.get("prompts")
        if not isinstance(prompts, list):
            raise ValueError("Invalid format. Expected a list of strings.")
        with open(SYSTEM_PROMPTS_FILE, "w", encoding="utf-8") as f:
            json.dump(prompts, f, indent=2)
        return {"status": "success"}
    except Exception as e:
        logger.error(f"Failed to write additional prompts: {e}")
        raise e
