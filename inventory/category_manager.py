from database.category_repository import (
    add_category,
    get_categories,
    archive_category,
    restore_category
)


def show_categories(active_only=True):

    categories = get_categories(active_only)

    if not categories:
        print("\nNo categories found.")
        return

    print("\n========== Categories ==========\n")

    for category in categories:

        status = "Active" if category["is_active"] else "Archived"

        print(f"""
ID          : {category['id']}
Name        : {category['name']}
Description : {category['description']}
Status      : {status}
-----------------------------
""")


def main():

    while True:

        print("""
========== CATEGORY MANAGER ==========

1. View Active Categories
2. View All Categories
3. Add Category
4. Archive Category
5. Restore Category
6. Exit
""")

        choice = input("Choose an option: ")

        if choice == "1":

            show_categories()

        elif choice == "2":

            show_categories(False)

        elif choice == "3":

            name = input("Category Name: ").strip()
            description = input("Description (Optional): ").strip()

            if add_category(name, description):
                print("\n✅ Category Added Successfully")
            else:
                print("\n❌ Category already exists")

        elif choice == "4":

            show_categories()

            category_id = int(input("Enter Category ID: "))

            archive_category(category_id)

            print("\n✅ Category Archived")

        elif choice == "5":

            show_categories(False)

            category_id = int(input("Enter Category ID: "))

            restore_category(category_id)

            print("\n✅ Category Restored")

        elif choice == "6":
            print("\nExiting Category Manager...")
            break

        else:
            print("\nInvalid Choice")


if __name__ == "__main__":
    main()