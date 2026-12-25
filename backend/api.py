
import os
import uuid

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from backend.tms_client import TMSClient
from backend.agent import generate_message
from backend.conversation import handle_reply

app = FastAPI(title="Dellivery NDR Rescue Evaluation API")

conversations = {}


class StartConversation(BaseModel):
    awb: str
    tms_api_key: str


class CustomerMessage(BaseModel):
    text: str


@app.post("/api/eval/conversations")
def start_conversation(data: StartConversation):

    if os.getenv("EVAL_ENABLED", "false").lower() != "true":
        raise HTTPException(
            status_code=403,
            detail="Evaluation API disabled"
        )

    tms = None

    try:
        tms = TMSClient(api_key=data.tms_api_key)

        shipment = tms.get_shipment(data.awb)
        event = shipment.get("data", shipment)

        conversation_id = str(uuid.uuid4())
        opening_message = generate_message(event)

        conversations[conversation_id] = {
            "awb": data.awb,
            "state": "start",
            "date": None,
            "slot": None,
            "messages": [opening_message],
            "tms_api_key": data.tms_api_key
        }

        return {
            "conversation_id": conversation_id,
            "messages": [{"text": opening_message}]
        }

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Could not start delivery conversation"
        )

    finally:
        if tms:
            tms.close()


@app.post("/api/eval/conversations/{conversation_id}/messages")
def send_message(conversation_id: str, data: CustomerMessage):

    conversation = conversations.get(conversation_id)

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    reply = handle_reply(
        data.text,
        conversation["state"]
    )

    message = reply["message"]

    if "date" in reply:
        conversation["date"] = reply["date"]

    if "slot" in reply:
        conversation["slot"] = reply["slot"]

    if reply["status"] == "confirmed":

        tms = None

        try:
            tms = TMSClient(
                api_key=conversation["tms_api_key"]
            )

            tms.schedule_reattempt(
                awb=conversation["awb"],
                date=conversation["date"],
                slot=conversation["slot"],
                note="Customer confirmed reattempt through rescue agent"
            )

        except Exception:
            raise HTTPException(
                status_code=502,
                detail="Could not confirm reattempt with TMS"
            )

        finally:
            if tms:
                tms.close()

    conversation["state"] = reply["status"]
    conversation["messages"].append(message)

    return {
        "messages": [{"text": message}]
    }
