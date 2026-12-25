def generate_message(event):

    reason = event["reason_code"]
    name = event["customer"]["name"]

    if reason == "CUSTOMER_NOT_REACHABLE":
        return (
            f"Hello {name}! Your delivery attempt was unsuccessful "
            "because our delivery partner could not reach you. "
            "Would you like to schedule another delivery?"
        )

    elif reason == "ADDRESS_ISSUE":
        return (
            f"Hello {name}! We couldn't deliver your order "
            "because of an address issue. Could you please confirm "
            "your delivery address?"
        )

    elif reason == "CUSTOMER_REFUSED":
        return (
            f"Hello {name}! We understand that you refused the delivery. "
            "Would you like to tell us the reason?"
        )

    return (
        f"Hello {name}! We noticed an issue with your delivery. "
        "How can we help you?"
    )