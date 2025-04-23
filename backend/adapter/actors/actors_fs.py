import json
import os
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] [%(module)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

# Path to the actors file
ACTORS_FILE = os.getenv("ACTORS_FILE", "./adapter/actors/actors.json")
logger.debug(f"Using ACTORS_FILE path: {ACTORS_FILE}")

def _load_actors():
    """Load actors from the JSON file and return as a dictionary keyed by actor name."""
    logger.debug("Starting _load_actors function.")
    logger.debug(f"ACTORS_FILE path: {ACTORS_FILE}")

    if not os.path.exists(ACTORS_FILE):
        logger.warning(f"Actors file does not exist: {ACTORS_FILE}. Returning empty dictionary.")
        return {}

    try:
        with open(ACTORS_FILE, "r") as file:
            logger.debug("Successfully opened actors file.")
            actors_list = json.load(file)
            logger.debug(f"Raw actors data: {actors_list}")

            if not isinstance(actors_list, list):
                raise ValueError("Invalid actors.json format: Expected a list.")

            # Ensure system_prompt is a list of strings
            for actor in actors_list:
                if isinstance(actor.get("system_prompt"), str):
                    actor["system_prompt"] = [actor["system_prompt"]]

            actors_dict = {actor["name"]: actor for actor in actors_list}
            logger.debug(f"Processed actors dictionary: {actors_dict}")
            return actors_dict
    except (json.JSONDecodeError, ValueError) as e:
        logger.error(f"Failed to load actors: {e}")
        return {}

# This is a method for limited details, need to rename later
def list_all_actors():
    """
    List all actors with their names and image URLs.

    Returns:
        list: A list of dictionaries containing actor names and image URLs.
    """
    logger.debug("Starting list_all_actors function.")
    actors = _load_actors()
    logger.debug(f"Loaded actors: {actors}")

    actor_list = [{"name": name, "image_url": details["image_url"]} for name, details in actors.items()]
    logger.debug(f"Processed actor list: {actor_list}")

    logger.debug("Finished list_all_actors function.")
    return actor_list

def actor_details(name):
    """
    Get details of a specific actor.

    Parameters:
        name (str): The name of the actor.

    Returns:
        dict: A dictionary containing the actor's details, or None if not found.
    """
    logger.debug(f"Fetching details for actor: {name}")
    actors = _load_actors()
    actor = actors.get(name)
    logger.debug(f"Actor details: {actor}")
    return actor

def get_all_actors():
    try:
        with open(ACTORS_FILE, "r", encoding="utf-8") as f:
            actors_data = json.load(f)
        print(type(actors_data))
        return actors_data
    except Exception as e:
        logger.error(f"Failed to read actors file: {e}")
        raise e

async def post_actors(request):
    try:
        data = await request.json()
        actors_data = data.get("actors")
        if not isinstance(actors_data, list):
            raise ValueError("Actors data must be a list.")
        with open(ACTORS_FILE, "w", encoding="utf-8") as f:
            json.dump(actors_data, f, indent=2)
        return {"status": "success"}
    except Exception as e:
        logger.error(f"Failed to write actors file: {e}")
        raise e