def handle_reply(reply, state="start"):

    reply = reply.strip().lower()

    if state == "start":

        if reply in ["yes", "y", "ok", "sure"]:
            return {
                "status": "collecting_date",
                "message": "Great! Which date would you prefer? Enter DD-MM-YYYY."
            }

        elif reply in ["no", "n"]:
            return {
                "status": "closed",
                "message": "No problem. Thank you for your response!"
            }

        return {
            "status": "start",
            "message": "Please reply Yes or No."
        }

    elif state == "collecting_date":

        return {
            "status": "collecting_slot",
            "date": reply,
            "message": "Which delivery slot do you prefer: Morning, Afternoon, or Evening?"
        }

    elif state == "collecting_slot":

        if reply in ["morning", "afternoon", "evening"]:
            return {
                "status": "confirmed",
                "slot": reply,
                "message": f"Your preferred delivery slot is {reply}. Thank you!"
            }

        return {
            "status": "collecting_slot",
            "message": "Please choose Morning, Afternoon, or Evening."
        }