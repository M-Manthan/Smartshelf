from database.product_repository import add_product
from database.category_repository import get_categories
from database.unit_repository import get_units


def choose_category():

    categories = get_categories()

    print("\n========== Categories ==========\n")

    for category in categories:
        print(f"{category['id']}. {category['name']}")

    while True:
        try:
            category_id = int(input("\nChoose Category ID: "))

            if any(category["id"] == category_id for category in categories):
                return category_id

            print("Invalid Category ID.")

        except ValueError:
            print("Please enter a valid number.")


def choose_unit():

    units = get_units()

    print("\n========== Units ==========\n")

    for unit in units:
        print(f"{unit['id']}. {unit['name']} ({unit['symbol']})")

    while True:
        try:
            unit_id = int(input("\nChoose Unit ID: "))

            if any(unit["id"] == unit_id for unit in units):
                return unit_id

            print("Invalid Unit ID.")

        except ValueError:
            print("Please enter a valid number.")


def main():

    print("\n========== ADD PRODUCT ==========\n")

    sku = input("SKU: ").strip()
    barcode = input("Barcode (Optional): ").strip()

    if barcode == "":
        barcode = None

    name = input("Product Name: ").strip()

    category_id = choose_category()
    unit_id = choose_unit()

    brand = input("Brand: ").strip()

    purchase_price = float(input("Purchase Price: "))
    selling_price = float(input("Selling Price: "))
    quantity = int(input("Opening Stock: "))
    min_stock = int(input("Minimum Stock: "))
    max_stock = int(input("Maximum Stock: "))

    expiry_date = input("Expiry Date (YYYY-MM-DD) or leave blank: ").strip()

    if expiry_date == "":
        expiry_date = None

    success = add_product(
        sku,
        barcode,
        name,
        category_id,
        unit_id,
        brand,
        purchase_price,
        selling_price,
        quantity,
        min_stock,
        max_stock,
        expiry_date
    )

    if success:
        print("\n✅ Product Added Successfully")
    else:
        print("\n❌ Failed to Add Product")


if __name__ == "__main__":
    main()