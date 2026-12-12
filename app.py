import streamlit as st
import sys
import csv
import io
from pathlib import Path

# Connect frontend to backend
project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root / "src"))

from order_processor import load_products
from validator import process_message


# Page configuration
st.set_page_config(
    page_title="WhatsApp Order Processor",
    page_icon="💬",
    layout="wide"
)


# Sample messages
SAMPLE_MESSAGES = """bhaiya 2 peti parle g aur 5kg chini bhej do - Sharma Store
Send 3 dozen Maggi + 1 case coke to Gupta General Store pls urgent
same as last week - Verma Traders
10 amul butter, 4 tata salt (sent from +91-98XXXXXX21, no name)
cancel the sugar from my previous order. Sharma
2 surf excel - Lakshmi Stores
Need 1 ctn good day & 6 thums up 2L, deliver before Saturday - Lakshmi Stores
[voice note transcript] haan bhaiya wo... teen... aashirvaad atta paanch kilo wala... Raju Kirana
Good morning sir"""


# Load product catalog
products = load_products()


# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = ""

if "valid_orders" not in st.session_state:
    st.session_state.valid_orders = []

if "review_orders" not in st.session_state:
    st.session_state.review_orders = []

if "total_messages" not in st.session_state:
    st.session_state.total_messages = 0

if "processed" not in st.session_state:
    st.session_state.processed = False


# Button functions
def load_samples():
    st.session_state.messages = SAMPLE_MESSAGES


def clear_all():
    st.session_state.messages = ""
    st.session_state.valid_orders = []
    st.session_state.review_orders = []
    st.session_state.total_messages = 0
    st.session_state.processed = False


# CSV generation
def generate_csv(rows, fields):

    def safe_value(value):

        if isinstance(value, str):
            if value.lstrip().startswith(
                ("=", "+", "-", "@", "\t", "\r", "\n")
            ):
                return "'" + value

        return value

    safe_rows = [
        {
            key: safe_value(value)
            for key, value in row.items()
        }
        for row in rows
    ]

    output = io.StringIO()

    writer = csv.DictWriter(
        output,
        fieldnames=fields
    )

    writer.writeheader()
    writer.writerows(safe_rows)

    return output.getvalue().encode("utf-8-sig")


# Sidebar
with st.sidebar:

    st.title("Order Assistant")

    st.caption("AI-powered order processing")

    st.divider()

    st.subheader("How to use")

    st.markdown("""
    1. Paste WhatsApp messages.
    2. Enter one message per line.
    3. Click Process Orders.
    4. Review flagged messages.
    5. Download the order CSV.
    """)

    st.divider()

    st.metric("Catalog products", len(products))

    with st.expander("View product catalog"):

        for sku, product in products.items():

            st.write(
                f"{sku} — {product['product']}"
            )

    st.divider()

    st.caption("Powered by Gemini AI and Python validation")


# Main heading
st.title("💬 WhatsApp Order Processor")

st.markdown(
    "Convert WhatsApp messages into clean, "
    "structured and downloadable order sheets."
)

st.warning(
    "Demo only: use sample or synthetic messages. "
    "Messages are processed by an external AI API. "
    "Do not enter confidential customer information."
)

st.divider()


# Input section
st.subheader("Paste WhatsApp Messages")

st.caption(
    "Enter one complete WhatsApp message per line."
)

st.text_area(
    "Order messages",
    key="messages",
    height=250,
    placeholder="Paste your WhatsApp orders here...",
    label_visibility="collapsed"
)


# Action buttons
col1, col2, col3 = st.columns([2, 1, 1])

with col1:

    process_button = st.button(
        "Process Orders",
        type="primary",
        use_container_width=True
    )

with col2:

    st.button(
        "Load Sample Messages",
        on_click=load_samples,
        use_container_width=True
    )

with col3:

    st.button(
        "Clear All",
        on_click=clear_all,
        use_container_width=True
    )


# Process messages
if process_button:

    messages = [
        message.strip()
        for message in st.session_state.messages.splitlines()
        if message.strip()
    ]

    if not messages:

        st.warning("Please enter at least one message.")

    elif len(messages) > 20:

        st.warning(
            "Please process a maximum of 20 messages per batch."
        )

    else:

        st.session_state.valid_orders = []
        st.session_state.review_orders = []
        st.session_state.total_messages = len(messages)
        st.session_state.processed = False

        progress_bar = st.progress(0)
        status = st.empty()

        for index, message in enumerate(messages):

            status.text(
                f"Processing message {index + 1} "
                f"of {len(messages)}..."
            )

            valid, review = process_message(
                message,
                products
            )

            st.session_state.valid_orders.extend(valid)
            st.session_state.review_orders.extend(review)

            progress_bar.progress(
                (index + 1) / len(messages)
            )

        status.empty()
        progress_bar.empty()

        st.session_state.processed = True

        st.success("Batch processing completed.")


# Results section
if st.session_state.processed:

    st.divider()

    st.subheader("Processing Summary")

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric(
        "Messages Processed",
        st.session_state.total_messages
    )

    metric2.metric(
        "Valid Order Rows",
        len(st.session_state.valid_orders)
    )

    metric3.metric(
        "Needs Human Review",
        len(st.session_state.review_orders)
    )


    # Valid orders
    st.divider()

    st.subheader("✅ Valid Orders")

    if st.session_state.valid_orders:

        st.dataframe(
            st.session_state.valid_orders,
            use_container_width=True,
            hide_index=True
        )

        csv_data = generate_csv(
            st.session_state.valid_orders,
            [
                "shop_name",
                "sku",
                "product",
                "quantity",
                "unit",
                "notes"
            ]
        )

        st.download_button(
            label="Download Orders CSV",
            data=csv_data,
            file_name="whatsapp_orders.csv",
            mime="text/csv",
            type="primary"
        )

    else:

        st.info("No valid orders found.")


    # Human review section
    st.divider()

    st.subheader("⚠️ Needs Human Review")

    if st.session_state.review_orders:

        for index, order in enumerate(
            st.session_state.review_orders,
            start=1
        ):

            with st.expander(
                f"Review {index}: {order['reason']}"
            ):

                st.write("Original message:")

                st.write(order["message"])

                st.warning(order["reason"])

        review_csv = generate_csv(
            st.session_state.review_orders,
            ["message", "reason"]
        )

        st.download_button(
            label="Download Human Review CSV",
            data=review_csv,
            file_name="human_review.csv",
            mime="text/csv"
        )

    else:

        st.success("No messages require human review.")


# Footer
st.divider()

st.caption(
    "WhatsApp Order Processor | "
    "AI-assisted order management system"
)