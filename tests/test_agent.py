
from backend.agent import generate_message


def sample_event(reason):
    return {
        "reason_code": reason,
        "customer": {
            "name": "Varshini"
        }
    }


def test_customer_not_reachable():
    event = sample_event("CUSTOMER_NOT_REACHABLE")
    message = generate_message(event)

    assert "Varshini" in message
    assert "could not reach you" in message


def test_address_issue():
    event = sample_event("ADDRESS_ISSUE")
    message = generate_message(event)

    assert "address issue" in message
    assert "confirm" in message


def test_customer_refused():
    event = sample_event("CUSTOMER_REFUSED")
    message = generate_message(event)

    assert "refused the delivery" in message


def test_unknown_reason():
    event = sample_event("UNKNOWN")
    message = generate_message(event)

    assert "delivery" in message
    assert "How can we help you?" in message
