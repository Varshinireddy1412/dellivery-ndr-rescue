
import sys
from pathlib import Path
from datetime import date

import streamlit as st
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from tms_client import TMSClient


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Dellivery Rescue",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# PROFESSIONAL LIGHT THEME
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');

/* Main application */
html, body, [data-testid="stAppViewContainer"],
[data-testid="stMain"], .stApp {
    background-color: #F4F7FA !important;
    color: #172B4D !important;
    font-family: 'DM Sans', sans-serif !important;
}

.block-container {
    max-width: 1450px;
    padding: 2rem 2.5rem 3rem 2.5rem;
}

/* Main text */
h1, h2, h3, h4, p, label {
    color: #172B4D;
    font-family: 'DM Sans', sans-serif;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #FFFFFF !important;
    border-right: 1px solid #E5EAF0;
}

[data-testid="stSidebar"] * {
    color: #26364D;
}

.brand {
    font-size: 25px;
    font-weight: 700;
    color: #183153 !important;
    letter-spacing: -1px;
}

.brand-sub {
    color: #8290A3 !important;
    font-size: 10px;
    letter-spacing: 1.5px;
    font-weight: 600;
    margin-top: 5px;
}

/* Header */
.eyebrow {
    color: #718096 !important;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.3px;
}

.page-title {
    color: #172B4D !important;
    font-size: 30px;
    font-weight: 700;
    margin-top: 7px;
    letter-spacing: -0.8px;
}

.page-description {
    color: #718096 !important;
    font-size: 13px;
    margin-top: 5px;
}

/* Cards */
.panel {
    background-color: #FFFFFF !important;
    border: 1px solid #E4EAF0;
    border-radius: 13px;
    padding: 20px;
    margin-bottom: 15px;
    color: #172B4D !important;
}

.panel * {
    color: #172B4D;
}

.small-label {
    color: #8290A3 !important;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1px;
}

.shipment-number {
    color: #183153 !important;
    font-size: 19px;
    font-weight: 700;
    margin-top: 8px;
}

.status-pill {
    display: inline-block;
    padding: 5px 11px;
    border-radius: 20px;
    background: #FFF4E5;
    color: #A65D00 !important;
    font-size: 11px;
    font-weight: 700;
}

hr {
    border-color: #E8EDF2 !important;
}

/* Metrics */
div[data-testid="stMetric"] {
    background: #FFFFFF !important;
    border: 1px solid #E4EAF0;
    border-radius: 12px;
    padding: 17px;
}

div[data-testid="stMetricLabel"] {
    color: #718096 !important;
}

div[data-testid="stMetricValue"] {
    color: #183153 !important;
}

/* Buttons */
.stButton > button {
    background: #FFFFFF !important;
    color: #26364D !important;
    border: 1px solid #D9E1EA !important;
    border-radius: 8px !important;
    min-height: 42px;
    font-weight: 600;
}

.stButton > button[kind="primary"] {
    background: #167D78 !important;
    color: #FFFFFF !important;
    border: 1px solid #167D78 !important;
}

.stButton > button:hover {
    border-color: #167D78 !important;
    color: #167D78 !important;
}

.stButton > button[kind="primary"]:hover {
    background: #11645F !important;
    color: #FFFFFF !important;
}

/* Input fields */
div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border-color: #D9E1EA !important;
    color: #172B4D !important;
}

div[data-baseweb="select"] * {
    color: #172B4D !important;
}

input, textarea {
    background-color: #FFFFFF !important;
    color: #172B4D !important;
    border-color: #D9E1EA !important;
}

[data-testid="stDateInput"] input {
    background: #FFFFFF !important;
    color: #172B4D !important;
}

/* Chat */
[data-testid="stChatMessage"] {
    background: #FFFFFF !important;
    border: 1px solid #E5EAF0 !important;
    border-radius: 12px !important;
    padding: 14px !important;
    margin-bottom: 12px;
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] span {
    color: #26364D !important;
}

/* Captions */
[data-testid="stCaptionContainer"] {
    color: #718096 !important;
}

/* Data table */
[data-testid="stDataFrame"] {
    background: #FFFFFF !important;
    border: 1px solid #E4EAF0;
    border-radius: 10px;
}

/* Hide footer */
footer {
    visibility: hidden;
}

/* Alerts */
[data-testid="stAlert"] {
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# LOAD TMS DATA
# ==========================================

@st.cache_data(ttl=60)
def load_shipments():

    tms = TMSClient()

    try:
        result = tms.get_ndr_page(
            page=1,
            per_page=50,
            status="open"
        )

        return result.get("data", [])

    finally:
        tms.close()


try:
    shipments = load_shipments()
    connection_error = None

except Exception as error:
    shipments = []
    connection_error = str(error)


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "page": "Customer Conversations",
    "chat_awb": None,
    "chat_state": "start",
    "chat_date": None,
    "chat_slot": None,
    "chat_messages": [],
    "completed_awbs": []
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("""
    <div style="padding: 12px 5px 25px 5px;">
        <div class="brand">📦 Dellivery</div>
        <div class="brand-sub">DELIVERY RESCUE PLATFORM</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("##### WORKSPACE")

    selected_page = st.radio(
        "Navigation",
        [
            "Customer Conversations",
            "Operations Overview"
        ],
        label_visibility="collapsed",
        index=(
            0 if st.session_state.page == "Customer Conversations"
            else 1
        )
    )

    st.session_state.page = selected_page

    st.divider()

    st.markdown("##### SYSTEM STATUS")

    if connection_error:
        st.error("TMS connection issue")
    else:
        st.success("TMS connected")

    st.caption("Environment: Sandbox")
    st.caption("Data source: Dellivery TMS")

    st.divider()

    st.caption("DELLIVERY RESCUE · PILOT")


# ==========================================
# MAIN HEADER
# ==========================================

st.markdown(
    f"""
    <div class="eyebrow">DELIVERY OPERATIONS / PILOT</div>
    <div class="page-title">{st.session_state.page}</div>
    <div class="page-description">
        Manage delivery exceptions and recover failed shipments.
    </div>
    """,
    unsafe_allow_html=True
)

st.write("")

if connection_error:
    st.error(f"TMS connection failed: {connection_error}")


# ==========================================
# CUSTOMER CONVERSATIONS
# ==========================================

if st.session_state.page == "Customer Conversations":

    if not shipments:
        st.warning("No shipment records could be loaded.")
        st.stop()

    shipment_options = {
        f'{item["awb"]} · {item["brand"]}': item
        for item in shipments
    }

    selected = st.selectbox(
        "Select shipment",
        list(shipment_options.keys())
    )

    shipment = shipment_options[selected]

    awb = shipment["awb"]

    customer = shipment.get("customer", {})
    address = shipment.get("address", {})

    customer_name = customer.get("name", "Customer")

    # Reset conversation when shipment changes
    if st.session_state.chat_awb != awb:

        st.session_state.chat_awb = awb
        st.session_state.chat_state = "start"
        st.session_state.chat_date = None
        st.session_state.chat_slot = None

        st.session_state.chat_messages = [
            {
                "role": "assistant",
                "text": (
                    f"Hello {customer_name}! Your delivery attempt "
                    "was unsuccessful because our delivery partner "
                    "could not reach you. Would you like to schedule "
                    "another delivery?"
                )
            }
        ]

    left, right = st.columns(
        [1.7, 1],
        gap="large"
    )

    # --------------------------------------
    # CUSTOMER CHAT
    # --------------------------------------

    with left:

        st.markdown("""
        <div class="panel">
            <div class="small-label">CUSTOMER SUPPORT</div>
            <div style="font-size:19px;font-weight:700;margin-top:7px;">
                Delivery recovery conversation
            </div>
            <div style="font-size:12px;color:#718096;margin-top:5px;">
                Customer assistance
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Conversation history
        for message in st.session_state.chat_messages:

            with st.chat_message(message["role"]):
                st.write(message["text"])

        # STEP 1: CUSTOMER RESPONSE
        if st.session_state.chat_state == "start":

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "Accept reattempt",
                    type="primary",
                    use_container_width=True
                ):

                    st.session_state.chat_messages.append({
                        "role": "user",
                        "text": "Yes, please reschedule."
                    })

                    st.session_state.chat_messages.append({
                        "role": "assistant",
                        "text": "Certainly. Please choose a convenient delivery date."
                    })

                    st.session_state.chat_state = "collecting_date"

                    st.rerun()

            with col2:

                if st.button(
                    "Decline",
                    use_container_width=True
                ):

                    st.session_state.chat_messages.append({
                        "role": "user",
                        "text": "No, thank you."
                    })

                    st.session_state.chat_messages.append({
                        "role": "assistant",
                        "text": "Understood. Thank you for your time."
                    })

                    st.session_state.chat_state = "closed"

                    st.rerun()

        # STEP 2: DATE COLLECTION
        elif st.session_state.chat_state == "collecting_date":

            selected_date = st.date_input(
                "Preferred delivery date",
                min_value=date.today()
            )

            if st.button("Continue", type="primary"):

                st.session_state.chat_date = selected_date.isoformat()

                st.session_state.chat_messages.append({
                    "role": "user",
                    "text": selected_date.strftime("%d %B %Y")
                })

                st.session_state.chat_messages.append({
                    "role": "assistant",
                    "text": "Thank you. Which delivery time works best?"
                })

                st.session_state.chat_state = "collecting_slot"

                st.rerun()

        # STEP 3: SLOT COLLECTION
        elif st.session_state.chat_state == "collecting_slot":

            selected_slot = st.selectbox(
                "Choose a delivery window",
                ["Morning", "Afternoon", "Evening"]
            )

            if st.button("Review request", type="primary"):

                st.session_state.chat_slot = selected_slot.lower()

                st.session_state.chat_messages.append({
                    "role": "user",
                    "text": selected_slot
                })

                st.session_state.chat_messages.append({
                    "role": "assistant",
                    "text": (
                        f"Your preferred delivery is "
                        f"{st.session_state.chat_date}, "
                        f"{selected_slot}. Please review and submit."
                    )
                })

                st.session_state.chat_state = "ready"

                st.rerun()

        # STEP 4: TMS WRITEBACK
        elif st.session_state.chat_state == "ready":

            st.info(
                f"Requested date: {st.session_state.chat_date}\n\n"
                f"Requested slot: {st.session_state.chat_slot}"
            )

            if st.button(
                "Confirm and schedule",
                type="primary"
            ):

                tms = TMSClient()

                try:

                    result = tms.schedule_reattempt(
                        awb=awb,
                        date=st.session_state.chat_date,
                        slot=st.session_state.chat_slot,
                        note="Customer confirmed through NDR Rescue"
                    )

                    st.session_state.chat_messages.append({
                        "role": "assistant",
                        "text": (
                            "Your reattempt request has been submitted "
                            "to our delivery system."
                        )
                    })

                    st.session_state.chat_state = "completed"

                    if awb not in st.session_state.completed_awbs:
                        st.session_state.completed_awbs.append(awb)

                    st.success("Reattempt submitted to TMS.")

                    with st.expander("TMS response"):
                        st.json(result)

                except Exception as error:

                    st.error(f"Could not submit reattempt: {error}")

                finally:
                    tms.close()

        # COMPLETED
        elif st.session_state.chat_state == "completed":

            st.success("Reattempt request submitted.")

        # CLOSED
        elif st.session_state.chat_state == "closed":

            st.info("Conversation closed.")

        st.write("")

        if st.button("Reset conversation"):

            st.session_state.chat_awb = None
            st.session_state.chat_state = "start"
            st.session_state.chat_messages = []

            st.rerun()

    # --------------------------------------
    # SHIPMENT INFORMATION
    # --------------------------------------

    with right:

        with st.container(border=True):

            st.markdown("##### SHIPMENT INFORMATION")

            st.markdown(f"### {awb}")

            st.warning("NDR OPEN")

            st.divider()

            st.caption("CUSTOMER")
            st.write(f"**{customer_name}**")

            st.divider()

            st.caption("BRAND")
            st.write(f"**{shipment.get('brand', 'N/A')}**")

            st.divider()

            st.caption("DELIVERY EXCEPTION")
            st.write(f"**{shipment.get('reason_code', 'N/A')}**")

            st.divider()

            st.caption("DELIVERY CITY")
            st.write(f"**{address.get('city', 'N/A')}**")

            st.divider()

            st.caption("PAYMENT MODE")
            st.write(f"**{shipment.get('payment_mode', 'N/A')}**")

        st.caption("Shipment details retrieved from TMS sandbox.")



# ==========================================
# OPERATIONS OVERVIEW
# ==========================================

elif st.session_state.page == "Operations Overview":

    if not shipments:
        st.warning("No shipment data available.")
        st.stop()

    total = len(shipments)

    unreachable = sum(
        1 for item in shipments
        if item.get("reason_code") == "CUSTOMER_NOT_REACHABLE"
    )

    completed = len(st.session_state.completed_awbs)

    st.markdown("### Performance snapshot")

    st.caption(
        "Statistics for the currently loaded shipment records."
    )

    m1, m2, m3, m4 = st.columns(4)

    m1.metric("NDR records loaded", total)
    m2.metric("Customer unreachable", unreachable)
    m3.metric("Other exceptions", total - unreachable)
    m4.metric("Demo reattempts submitted", completed)

    st.write("")

    st.markdown("### Shipment exception queue")

    rows = []

    for item in shipments:

        rows.append({
            "AWB": item.get("awb"),
            "Brand": item.get("brand"),
            "Customer": item.get("customer", {}).get("name"),
            "Reason": item.get("reason_code"),
            "City": item.get("address", {}).get("city"),
            "Payment": item.get("payment_mode"),
            "Status": (
                "Reattempt submitted"
                if item.get("awb") in st.session_state.completed_awbs
                else "Open NDR"
            )
        })

    df = pd.DataFrame(rows)

    search_col, reason_col, status_col = st.columns([2, 1, 1])

    with search_col:
        search = st.text_input("Search shipment or brand")

    with reason_col:

        reasons = (
            ["All"]
            + sorted(df["Reason"].dropna().unique().tolist())
        )

        selected_reason = st.selectbox(
            "Failure reason",
            reasons
        )

    with status_col:

        statuses = [
            "All",
            "Open NDR",
            "Reattempt submitted"
        ]

        selected_status = st.selectbox(
            "Shipment status",
            statuses
        )

    if search:

        df = df[
            df["AWB"].astype(str).str.contains(
                search,
                case=False,
                na=False
            )
            |
            df["Brand"].astype(str).str.contains(
                search,
                case=False,
                na=False
            )
        ]

    if selected_reason != "All":
        df = df[df["Reason"] == selected_reason]

    if selected_status != "All":
        df = df[df["Status"] == selected_status]

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Export shipment report",
        data=df.to_csv(index=False),
        file_name="dellivery_operations_report.csv",
        mime="text/csv"
    )
