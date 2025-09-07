import datetime

# Mutable dictionary of users and their attributes
users = {
    'user1': {
        'role': 'admin',
        'department': 'IT',
        'clearance_level': 5,
        'projects': ['project1', 'project2'],
        'location': 'office'
    },
    'user2': {
        'role': 'employee',
        'department': 'Finance',
        'clearance_level': 2,
        'projects': ['project1'],
        'location': 'office'
    }
    # New users added via registration
}

def check_access(user, file_metadata):
    user_attr = users.get(user)
    file_attr = file_metadata.get('properties', {})

    print(f"[ABAC] Check access for user '{user}': user_attr={user_attr}")
    print(f"[ABAC] File '{file_metadata.get('name')}' properties: {file_attr}")

    # Deny immediately if missing critical information
    if not user_attr:
        print("[ABAC] Denied: Missing user attributes")
        return False
    if not file_attr:
        print("[ABAC] Denied: Missing file properties")
        return False

    required_file_props = ['department', 'access_level', 'uploaded_by']
    missing = [p for p in required_file_props if p not in file_attr]
    if missing:
        print(f"[ABAC] Denied: File missing required properties: {missing}")
        return False

    # Time restriction: access only during 9am to 5pm if applicable
    current_hour = datetime.datetime.now().hour
    if file_attr.get('time_restricted') == 'true' and (current_hour < 9 or current_hour > 17):
        print("[ABAC] Denied: Outside allowed access hours")
        return False

    policies = [
        # Admin can access all
        lambda u, f: u.get('role') == 'admin',

        # Same department, public files accessible to employees/admins
        lambda u, f: u.get('department').lower() == f.get('department').lower() and f.get('access_level') == 'public',

        # Same department, restricted files only accessible to admins
        lambda u, f: u.get('department').lower() == f.get('department').lower() and f.get('access_level') == 'restricted' and u.get('role') == 'admin',

        # Uploader access
        lambda u, f: f.get('uploaded_by') == user
    ]

    for idx, policy in enumerate(policies, 1):
        try:
            if policy(user_attr, file_attr):
                print(f"[ABAC] Access granted by policy #{idx}")
                return True
        except Exception as e:
            print(f"[ABAC] Policy #{idx} error: {e}")

    print("[ABAC] Denied: No policy matched")
    return False
