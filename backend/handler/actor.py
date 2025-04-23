from fastapi import Request, HTTPException
import logging
import adapter.actors.actors_fs as actors

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] [%(module)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

def actor_get():
    try:
        return actors.list_all_actors()  # Fetch actor names and image URLs from the actors module
    except Exception as e:
        logger.error(f"Error fetching actors: {e}")
        raise HTTPException(status_code=500, detail=str(e)) from e

def actor_prompt_get():
    try:
        return actors.get_all_actors()
    except Exception as e:
        logger.error(f"Error fetching actors: {e}")
        raise HTTPException(status_code=500, detail=str(e)) from e

async def actor_prompt_post(request: Request):
    try:
        return actors.post_all_actors(request)
    except Exception as e:
        logger.error(f"Error fetching actors: {e}")
        raise HTTPException(status_code=500, detail=str(e)) from e