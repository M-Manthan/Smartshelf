from database.product_repository import get_all_products


def main():

    products = get_all_products()

    if not products:
        print("\nNo products found.")
        return

    print("\n========== PRODUCT LIST ==========\n")

    for product in products:

        print(f"""
ID             : {product['id']}
SKU            : {product['sku']}
Barcode        : {product['barcode']}
Name           : {product['name']}
Category       : {product['category']}
Unit           : {product['unit']}
Brand          : {product['brand']}
Purchase Price : ₹{product['purchase_price']}
Selling Price  : ₹{product['selling_price']}
Quantity       : {product['quantity']}
Minimum Stock  : {product['min_stock']}
Maximum Stock  : {product['max_stock']}
Expiry Date    : {product['expiry_date']}
-----------------------------------------------
""")


if __name__ == "__main__":
    main()