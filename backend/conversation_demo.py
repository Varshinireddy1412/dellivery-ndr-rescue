from conversation import handle_reply

state = "start"

while state != "confirmed" and state != "closed":

    reply = input("\nCustomer: ")

    result = handle_reply(reply, state)

    print("\nAgent:", result["message"])

    state = result["status"]

    if "date" in result:
        print("Selected date:", result["date"])

    if "slot" in result:
        print("Selected slot:", result["slot"])

    if state == "collecting_slot" and "date" in result:
        state = "collecting_slot"