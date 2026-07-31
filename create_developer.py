"""
Creates a 'developer' account — the only role that can see the
Monitoring page. This is intentionally NOT reachable from any
in-app screen or button, so shop admins/staff can never create
one for themselves, even if they have an admin account.

Run this once, locally, from the project root:

    python create_developer.py

You'll be prompted for a username, email, and password.
"""

import getpass

from database.auth_repository import create_user


def main():
    print("=== SmartShelf: Create Developer Account ===")
    print("This account will have access to the Monitoring page only")
    print("you should use. It does not affect shop admin/staff accounts.\n")

    username = input("Username: ").strip()
    email = input("Email: ").strip()
    password = getpass.getpass("Password (min 6 characters): ")
    confirm = getpass.getpass("Confirm Password: ")

    if password != confirm:
        print("\n❌ Passwords do not match. Nothing was created.")
        return

    success, error = create_user(username, password, role="developer", email=email)

    if success:
        print(f"\n✅ Developer account '{username}' created.")
        print("Log in with these credentials to see the Monitoring page.")
    else:
        print(f"\n❌ {error}")


if __name__ == "__main__":
    main()
