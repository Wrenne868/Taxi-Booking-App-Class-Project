import db
db.register_user("Test Two", "868-555-0101", "two@email.com", "pass123")
print(db.login_user("two@email.com", "pass123"))
