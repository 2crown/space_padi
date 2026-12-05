from roles.role_model import RoleModel
for c in RoleModel.__table__.columns:
    print(c.name, c.type, "nullable =", c.nullable)