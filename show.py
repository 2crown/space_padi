from user.models.user_account_model import UserModel
for c in UserModel.__table__.columns:
    print(c.name, c.type, "nullable =", c.nullable)