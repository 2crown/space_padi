from pydantic import BaseModel, Field
from datetime import date
from typing import List, Optional

class OtherLanguages(BaseModel):
    name: str

class SocialMediaProfile(BaseModel):
    name: str
    url: str

class Religion(BaseModel):
    name: str

class EthnicGroup(BaseModel):
    name: str

class Allergy(BaseModel):
    name: str

class UserSocialInfoBaseSchema(BaseModel):
    id: str
    user_account_id: str
    english_language_level: bool = True
    can_speak_nigerian_pidgin_english: bool
    indigenous_languages_spoken: Optional[List[OtherLanguages]]
    social_medial_profile_link: Optional[List[SocialMediaProfile]]
    religious_preference: Optional[List[Religion]]
    ethnic_group_preference: Optional[List[EthnicGroup]]
    hobbies: str = Field(max_length=225)
    allergies: Optional[List[Allergy]]