from database.unit_repository import (
    add_unit,
    get_units,
    archive_unit,
    restore_unit
)


def show_units(active_only=True):
    units = get_units(active_only)

    if not units:
        print("\nNo units found.")
        return

    print("\n========== Units ==========\n")

    for unit in units:
        status = "Active" if unit["is_active"] else "Archived"

        print(f"""
ID          : {unit['id']}
Name        : {unit['name']}
Symbol      : {unit['symbol']}
Description : {unit['description']}
Status      : {status}
-----------------------------
""")


def main():

    while True:

        print("""
========== UNIT MANAGER ==========

1. View Active Units
2. View All Units
3. Add Unit
4. Archive Unit
5. Restore Unit
6. Exit
""")

        choice = input("Choose an option: ")

        if choice == "1":
            show_units()

        elif choice == "2":
            show_units(False)

        elif choice == "3":

            name = input("Unit Name: ").strip()
            symbol = input("Symbol: ").strip()
            description = input("Description (Optional): ").strip()

            if add_unit(name, symbol, description):
                print("\n✅ Unit Added Successfully")
            else:
                print("\n❌ Unit already exists")

        elif choice == "4":

            show_units()

            unit_id = int(input("\nEnter Unit ID: "))

            archive_unit(unit_id)

            print("\n✅ Unit Archived")

        elif choice == "5":

            show_units(False)

            unit_id = int(input("\nEnter Unit ID: "))

            restore_unit(unit_id)

            print("\n✅ Unit Restored")

        elif choice == "6":
            break

        else:
            print("\nInvalid Choice")


if __name__ == "__main__":
    main()