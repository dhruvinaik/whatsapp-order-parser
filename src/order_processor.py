
import csv
from pathlib import Path


def load_products():
    """
    Load all products from the products.csv file.
    """

    # Find the project root directory
    project_root = Path(__file__).resolve().parent.parent

    # Locate the product catalog
    catalog_path = project_root / "data" / "products.csv"

    products = {}

    # Read the CSV file
    with open(catalog_path, mode="r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            sku = row["sku"]

            products[sku] = {
                "sku": sku,
                "product": row["product"],
                "base_unit": row["base_unit"],
                "pack1_name": row["pack1_name"],
                "pack1_factor": int(row["pack1_factor"]) if row["pack1_factor"] else None,
                "pack2_name": row["pack2_name"],
                "pack2_factor": int(row["pack2_factor"]) if row["pack2_factor"] else None
            }

    return products

def convert_quantity(products, sku, quantity, unit):
    if sku not in products:
        raise ValueError(f"Unknown product SKU: {sku}")

    product = products[sku]

    if quantity <= 0:
        raise ValueError("Quantity must be positive")

    unit = unit.strip().lower().rstrip("s")
    base_unit = product["base_unit"].lower().rstrip("s")

    if unit == base_unit:
        return quantity

    for pack_number in [1, 2]:
        pack_name = product[f"pack{pack_number}_name"]
        pack_factor = product[f"pack{pack_number}_factor"]

        if pack_name and pack_factor:
            accepted_units = [
                name.strip().lower().rstrip("s")
                for name in pack_name.split("/")
            ]

            if unit in accepted_units:
                return quantity * pack_factor

    raise ValueError(
        f"Cannot convert '{unit}' for {product['product']}"
    )

def match_product(products, product_name):

    product_name = product_name.lower().strip()

    aliases = {
        "P01": ["parle-g", "parle g", "parleg"],
        "P02": ["sugar", "loose sugar", "chini"],
        "P03": ["maggi", "maggi 70g"],
        "P04": ["coke", "coca cola", "coca-cola"],
        "P05": ["amul butter", "butter"],
        "P06": ["tata salt", "salt"],
        "P07": ["surf excel", "surf excel 500g"],
        "P08": ["surf excel", "surf excel 1kg"],
        "P09": ["good day", "goodday"],
        "P10": ["thums up", "thumbs up"],
        "P11": ["aashirvaad atta", "atta"]
    }

    matches = []

    for sku, product in products.items():

        catalog_name = product["product"].lower()

        if (
            product_name == catalog_name
            or product_name in aliases.get(sku, [])
        ):
            matches.append(sku)

    if len(matches) == 1:
        return {
            "status": "matched",
            "sku": matches[0],
            "reason": ""
        }

    elif len(matches) > 1:
        return {
            "status": "review",
            "sku": None,
            "reason": "Ambiguous product: " + product_name
        }

    else:
        return {
            "status": "review",
            "sku": None,
            "reason": "Unknown product: " + product_name
        }

    
if __name__ == "__main__":

    catalog = load_products()

    print("Products loaded:", len(catalog))

    print("\n--- QUANTITY CONVERSION TESTS ---")

    test_orders = [
        ("P01", 2, "peti"),
        ("P03", 3, "dozen"),
        ("P03", 1, "case"),
        ("P04", 2, "case"),
        ("P09", 1, "carton"),
        ("P10", 6, "case"),
        ("P02", 5, "kg"),
    ]

    for sku, quantity, unit in test_orders:

        result = convert_quantity(
            catalog,
            sku,
            quantity,
            unit
        )

        product_name = catalog[sku]["product"]
        base_unit = catalog[sku]["base_unit"]

        print(
            f"{quantity} {unit} {product_name} "
            f"= {result} {base_unit}"
        )

    print("\n--- PRODUCT MATCHING TESTS ---")

    test_products = [
        "Parle G",
        "Coke",
        "Maggi",
        "Surf Excel",
        "Surf Excel 500g",
        "Surf Excel 1kg",
        "Pepsi",
        "Amul Butter"
    ]

    for name in test_products:
        result = match_product(catalog, name)
        print(name, "->", result)