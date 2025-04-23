import logging
import json
import uuid
from fastapi import Request

import adapter.llm.llm_connector_azure as llm


logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] [%(module)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

async def event_post(request: Request):
    logger.info("Received event request")
    data = await request.json()
    logger.debug("Request payload:\n%s", json.dumps(data, indent=4))

    actor = data.get("actor", "Unknown")
    context = data.get("context", "Unknown")
    action = data.get("action", "Unknown")
    event_type = data.get("type")
    event_id = data.get("event_id", str(uuid.uuid4()))  # Generate a new event ID if not provided

    logger.debug(
        "Event Details:\n%s",
        json.dumps({
            "Actor": actor,
            "Context": context,
            "Action": action,
            "EventType": event_type,
            "event_id": event_id
        }, indent=4)
    )

    # Call the LLM connector
    llm_result = llm.call(actor=actor, context=context, action=action, eventType=event_type, event_id=event_id)
    logger.debug("LLM Result:\n%s", json.dumps(llm_result, indent=4))

    return {
        "status": "success",
        "event_id": event_id,
        "llm_result": llm_result
    }
