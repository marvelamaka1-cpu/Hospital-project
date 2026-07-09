from auth import ROLE_PERMISSIONS
from constants import MENU_OPTIONS


def display_menu(user):

    role = user["role"]

    permissions = ROLE_PERMISSIONS.get(role, set())

    print("\n" + "=" * 60)
    print("        ABA SPECIALIST HOSPITAL")
    print("    Emergency Triage Management System")
    print("=" * 60)

    print(f"Logged in as : {user['username']}")
    print(f"Role         : {role}")

    print("=" * 60)

    for option in sorted(permissions, key=int):

        print(f"{option}. {MENU_OPTIONS[option]}")