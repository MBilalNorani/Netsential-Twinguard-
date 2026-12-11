
# Test NetSentinel registration and login

from modules.auth import register_user, login_user

# Create a test account
success, result = register_user(
    "bilal",
    "bilal@test.local",
    "Netsential@123"
)

print("Registration:", result)

# Try logging in with the same account
success, result = login_user(
    "bilal",
    "Netsential@123"
)

if success:
    print("Login: SUCCESS")
    print("Welcome,", result["username"])
else:
    print("Login:", result)
