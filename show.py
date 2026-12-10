from user.models.social_and_personal_preferences_model import UserSocialPersonalPreferencesModel
for c in UserSocialPersonalPreferencesModel.__table__.columns:
    print(c.name, c.type, "nullable =", c.nullable)