import json
import math

from order_processor import (
    load_products,
    match_product,
    convert_quantity
)

from ai_extractor import extract_order


def process_message(message, products):

    valid_orders = []
    review_orders = []

    def add_review(reason):
        review_orders.append({
            "message": message,
            "reason": reason
        })

    # Extract information using Gemini
    try:
        extracted = extract_order(message)
    except Exception:
        add_review("AI extraction failed")
        return valid_orders, review_orders

    if not isinstance(extracted, dict):
        add_review("Invalid AI response")
        return valid_orders, review_orders

    shop_name = extracted.get("shop_name")
    message_type = extracted.get("message_type")

    # Check whether it is a new order
    if message_type != "order":
        add_review(
            extracted.get("reason")
            or "Not a new order"
        )
        return valid_orders, review_orders

    # Check shop name
    if not isinstance(shop_name, str) or not shop_name.strip():
        add_review("Shop name is missing")
        return valid_orders, review_orders

    items = extracted.get("items")

    if not isinstance(items, list) or not items:
        add_review("No products found")
        return valid_orders, review_orders

    for item in items:

        if not isinstance(item, dict):
            add_review("Invalid item format")
            continue

        product_name = item.get("product_name")
        quantity = item.get("quantity")
        unit = item.get("unit")
        notes = item.get("notes") or ""

        # Validate product name
        if not isinstance(product_name, str) or not product_name.strip():
            add_review("Product name is missing")
            continue

        # Match product with catalog
        match = match_product(products, product_name)

        if match["status"] != "matched":
            add_review(match["reason"])
            continue

        sku = match["sku"]
        product = products[sku]

        # Validate quantity
        if (
            isinstance(quantity, bool)
            or not isinstance(quantity, (int, float))
            or not math.isfinite(quantity)
            or quantity <= 0
        ):
            add_review(
                f"Invalid quantity for {product_name}"
            )
            continue

        # Use base unit when unit is omitted
        if unit is None:
            if product["base_unit"].lower() == "kg":
                add_review("Weight unit is missing")
                continue

            unit = product["base_unit"]
            notes = f"{notes} | Base unit assumed".strip(" |")

        if not isinstance(unit, str):
            add_review(f"Invalid unit for {product_name}")
            continue

        # Normalize common abbreviations
        unit_aliases = {
            "ctn": "carton",
            "ctns": "carton",
            "kgs": "kg",
            "kilogram": "kg",
            "kilograms": "kg"
        }

        unit = unit.strip().lower()
        unit = unit_aliases.get(unit, unit)

        # Convert quantity into base units
        try:
            base_quantity = convert_quantity(
                products,
                sku,
                quantity,
                unit
            )

            if (
                product["base_unit"].lower() != "kg"
                and base_quantity % 1 != 0
            ):
                raise ValueError(
                    "Fractional quantity for indivisible product"
                )

        except ValueError as error:
            add_review(str(error))
            continue

        # Add validated order
        valid_orders.append({
            "shop_name": shop_name.strip(),
            "sku": sku,
            "product": product["product"],
            "quantity": base_quantity,
            "unit": product["base_unit"],
            "notes": notes
        })

    return valid_orders, review_orders


# Test all assignment sample messages
if __name__ == "__main__":

    products = load_products()

    messages = [
        "bhaiya 2 peti parle g aur 5kg chini bhej do - Sharma Store",

        "Send 3 dozen Maggi + 1 case coke to Gupta General Store pls urgent",

        "same as last week - Verma Traders",

        "10 amul butter, 4 tata salt (sent from +91-98XXXXXX21, no name)",

        "cancel the sugar from my previous order. Sharma",

        "2 surf excel - Lakshmi Stores",

        "Need 1 ctn good day & 6 thums up 2L, deliver before Saturday - Lakshmi Stores",

        "[voice note transcript] haan bhaiya wo... teen... aashirvaad atta paanch kilo wala... Raju Kirana",

        "Good morning sir"
    ]

    all_valid_orders = []
    all_review_orders = []

    for index, message in enumerate(messages, start=1):

        print("\n" + "=" * 60)
        print(f"TEST MESSAGE {index}")
        print(message)

        valid, review = process_message(
            message,
            products
        )

        all_valid_orders.extend(valid)
        all_review_orders.extend(review)

        print("\nVALID ORDERS:")
        print(json.dumps(valid, indent=4))

        print("\nHUMAN REVIEW:")
        print(json.dumps(review, indent=4))

    print("\n" + "=" * 60)
    print("FINAL TEST SUMMARY")
    print("Total messages:", len(messages))
    print("Valid order rows:", len(all_valid_orders))
    print("Human review entries:", len(all_review_orders))