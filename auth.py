import pwinput

import json
import hashlib
ROLE_PERMISSIONS = {

    "Administrator": {
        "1", "2", "3", "4", "5", "6", "7",
        "8", "9", "10", "11", "12", "13",
        "14", "15", "16", "17"
    },

    "Doctor": {
        "3", "4", "7", "8", "9", "17"
    },

    "Nurse": {
        "1", "2", "3", "5", "6", "7", "17"
    },

    "Receptionist": {
        "1", "2", "3", "4", "10", "11", "12", "17"
    }

}

class Authentication:

    def __init__(self):

        with open("users.json", "r", encoding="utf-8") as file:

            self.users = json.load(file)

    def hash_password(self, password):

        return hashlib.sha256(
            password.encode()
        ).hexdigest()

    # ← Replace the old login() with the new one here
    def login(self):

        attempts = 3

        while attempts > 0:

            print("\n" + "=" * 60)
            print("         ABA SPECIALIST HOSPITAL")
            print("     Emergency Triage Management System")
            print("=" * 60)

            print("\nAvailable Roles\n")

            print("• Administrator")
            print("• Doctor")
            print("• Nurse")
            print("• Receptionist")

            print("\n" + "-" * 60)
            print("Please enter your login credentials")
            print("-" * 60)

            username = input("Username: ").strip()

            password = self.hash_password(
                pwinput.pwinput(
                    prompt="Password: ",
                    mask="*"
                ).strip()
            )

            for user in self.users:

                if (
                    user["username"] == username
                    and user["password"] == password
                ):

                    print("\n✓ Login successful.")
                    print(f"Welcome {user['role']}!")

                    return user

            attempts -= 1

            print("\n Invalid username or password.")
            print(f"Attempts remaining: {attempts}")

        print("\nToo many failed login attempts.")

        return None

    def has_permission(self, user, option):

        role = user["role"]

        return option in ROLE_PERMISSIONS.get(
            role,
            set()
        )