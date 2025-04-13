import json
import os

# Path to the actors file
ACTORS_FILE = os.getenv("ACTORS_FILE", "./actors.json")

def _load_actors():
    """Load actors from the JSON file and return as a dictionary keyed by actor name."""
    if not os.path.exists(ACTORS_FILE):
        return {}
    with open(ACTORS_FILE, "r") as file:
        actors_list = json.load(file)
        return {actor["name"]: actor for actor in actors_list}

def list_all_actors():
    """
    List all actors with their names and image URLs.

    Returns:
        list: A list of dictionaries containing actor names and image URLs.
    """
    actors = _load_actors()
    return [{"name": name, "image_url": details["image_url"]} for name, details in actors.items()]

def actor_details(name):
    """
    Get details of a specific actor.

    Parameters:
        name (str): The name of the actor.

    Returns:
        dict: A dictionary containing the actor's details, or None if not found.
    """
    actors = _load_actors()
    return actors.get(name)
