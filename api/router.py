from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from exchange.routing import route_to_parse


router = APIRouter()


class TriggerRequest(BaseModel):
    message: str


@router.post("/trigger")
async def trigger(request: TriggerRequest):
    """Trigger the processing pipeline by sending a message to the parse worker.

    Args:
        request: The request body containing the message

    Returns:
        dict: Status of the message submission
    """
    try:
        print(request.message)
        print("Sending message to parse worker")
        route_to_parse(request.message)
        print("Message sent to parse worker")
        return {"status": "success", "message": "Message sent to processing pipeline", "data": request.message}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send message to pipeline: {str(e)}")
