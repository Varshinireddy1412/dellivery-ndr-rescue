from tms_client import TMSClient
from agent import generate_message


def main():
    tms = TMSClient()

    try:
        result = tms.get_ndr_page(
            page=1,
            per_page=5,
            status="open"
        )

        events = result["data"]

        print("AI DELIVERY RESCUE AGENT")
        print("------------------------")

        for event in events:
            print("\nAWB:", event["awb"])
            print("Brand:", event["brand"])

            message = generate_message(event)

            print("\nCustomer message:")
            print(message)

    except Exception as error:
        print("Error:", error)

    finally:
        tms.close()


if __name__ == "__main__":
    main()