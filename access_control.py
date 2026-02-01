def has_access(role, action):
    permissions = {
        "Student": [
            "view_exams",
            "take_exam",
            "view_results"
        ],
        "Teacher": [
            "view_students",
            "view_reports",
            "create_exam"  # Faculty can create exams
        ],
        "Faculty": [
            "view_students",
            "view_reports",
            "create_exam"
        ],
        "Admin": [
            "view_users",        # View all students and faculty
            "delete_results",    # Delete student exam results
            "view_reports",      # Access system reports
            "view_students",     # View student details
            "view_exams"         # View all exams
        ]
    }
    return role in permissions and action in permissions[role]
