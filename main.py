import os
from dotenv import load_dotenv
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
#from passlib.context import CryptContext
from starlette.exceptions import HTTPException as starletteHHTPException
from functools import lru_cache
from contextlib import asynccontextmanager
import config
from database import init_db
from lib.authentication import (
    get_access_token_secret,
    get_current_user,
    get_nextauth_jwt,
)


#MODELS IMPORTATION BEGINS
#post-models
from address.models.post_address import PostAddressModel
from post.models.post_comment_model import PostCommentModel
from post.models.post_model import PostModel
from post.models.post_type_model import PostTypesModel
from post.models.post_image_model import PostImageUrlModel

#address-models
from user.models.user_address_model import UserAddressModel
from address.models.local_government_model import LGAModel
from address.models.state_model import StateModel
from address.models.zone_model import ZoneModel
from address.models.post_address import PostAddressModel

from user.models.additional_preferences_model import UserAdditionalPreferencesModel
from user.models.indigenous_languages_model import IndigenousLanguagesModel
from roles.role_model import RoleModel
from user.models.living_preferences_model import UserLivingPreferencesModel
from user.models.student_user_record_model import StudentUserModel
from user.models.social_and_personal_preferences_model import UserSocialPersonalPreferencesModel

from user.models.user_attributes_model import UserAttributesModel
from user.models.user_financial_information_model import UserFinancialInformationModel
from user.models.user_images_model import UserImageUrlModel
from user.models.user_lifestyle_prefrences_model import UserLifestylePreferencesModel
from user.models.user_onboarding_model import UserOnboardingStateModel
from user.models.user_personal_info_model import UserPersonalInfoModel
from user.models.user_references_model import UserReferencesModel
from user.models.user_verification_documents import UserVrificatioDocumentModel
from user.models.guest_message_model import GuestMessageModel
from user.models.guest_message_reply_model import GuestMessageReplyModel

from roles.role_model import RoleModel


#MODEL IMPORTATION ENDS

#ROUTES
from user.routers.user_routers import user_router
from user.routers.auth_router import auth_router
from address.routers.zone_router import zone_router
from address.routers.state_router import state_router
from user.routers.user_profile_router import spec_router
from user.routers.user_onboarding_router import onboarding_router
from address.routers.lga_router import lga_router
from user.routers.guest_message_router import guest_message_router


from roles.role_routes import role_router



from live_message.services import chat_endpoint

load_dotenv()
get_access_token_secret()
get_nextauth_jwt()

@asynccontextmanager
async def lifespan(app:FastAPI):
    print(f'{app} starting up')
    await init_db()

    yield
    print(f'{app} shutting down')



app = FastAPI(
    title='Space Padi',
    version='0.1.0',
    lifespan=lifespan,
)

#Routers
app.include_router( user_router)
app.include_router(auth_router)
app.include_router(zone_router)
app.include_router(state_router)
app.include_router(spec_router)
app.include_router(onboarding_router)
app.include_router(lga_router)
app.include_router(role_router) 
app.include_router(guest_message_router)

client_url = os.environ.get("CLIENT_URL")
origins = [
    f"{client_url}",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

"""@app.websocket("/ws/chat")
async def chat():
    return chat_endpoint(websocket=WebSocket)"""

@app.exception_handler(starletteHHTPException)
async def http_exception_handler(request, exc):
    print(f'{repr(exc)}')
    return PlainTextResponse(str(exc.detail), status_code=exc.status_code)

@lru_cache()
def get_settings():
    return config.Settings()



@app.get("/", dependencies=[Depends(get_current_user)])
async def greet():
    return {"Greet": f"Hi"}

