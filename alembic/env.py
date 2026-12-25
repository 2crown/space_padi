# alembic/env.py
import asyncio
import os
from logging.config import fileConfig

from dotenv import load_dotenv
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config
from sqlalchemy.engine import make_url
from alembic import context

# Load .env BEFORE reading env vars
load_dotenv()

from base import Base

config = context.config

DATABASE_URL = os.getenv("SPACE_PADI_DATABASE_URL") or os.getenv(
    "SPACE_PADI_DATABASE_URL"
)
if not DATABASE_URL:
    raise RuntimeError(
        "SPACE_PADI_DATABASE_URL must be set in .env"
    )

database_url = make_url(DATABASE_URL)
if database_url.drivername.startswith("postgresql"):
    database_url = database_url.set(drivername="postgresql+asyncpg")
config.set_main_option(
    "sqlalchemy.url",
    database_url.render_as_string(hide_password=False).replace("%", "%%"),
)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

from address.models.local_government_model import LGAModel  # noqa: F401
from address.models.post_address import PostAddressModel  # noqa: F401
from address.models.state_model import StateModel  # noqa: F401
from address.models.zone_model import ZoneModel  # noqa: F401
from post.models.post_comment_model import PostCommentModel  # noqa: F401
from post.models.post_image_model import PostImageUrlModel  # noqa: F401
from post.models.post_model import PostModel  # noqa: F401
from post.models.post_type_model import PostTypesModel  # noqa: F401
from user.models.additional_preferences_model import UserAdditionalPreferencesModel  # noqa: F401
from user.models.indigenous_languages_model import IndigenousLanguagesModel  # noqa: F401
from user.models.living_preferences_model import UserLivingPreferencesModel  # noqa: F401
from user.models.social_and_personal_preferences_model import (  # noqa: F401
    UserSocialPersonalPreferencesModel,
)
from user.models.student_user_record_model import StudentUserModel  # noqa: F401
from user.models.user_account_model import UserModel  # noqa: F401
from roles.role_model import RoleModel  # noqa: F401
from user.models.user_address_model import UserAddressModel  # noqa: F401
from user.models.user_attributes_model import UserAttributesModel  # noqa: F401
from user.models.user_financial_information_model import UserFinancialInformationModel  # noqa: F401
from user.models.user_images_model import UserImageUrlModel  # noqa: F401
from user.models.user_lifestyle_prefrences_model import UserLifestylePreferencesModel  # noqa: F401
from user.models.user_onboarding_model import UserOnboardingStateModel  # noqa: F401
from user.models.user_personal_info_model import UserPersonalInfoModel  # noqa: F401
from user.models.user_references_model import UserReferencesModel  # noqa: F401
from user.models.user_verification_documents import UserVrificatioDocumentModel  # noqa: F401
from roles.role_model import RoleModel
from user.models.guest_message_model import GuestMessageModel  # noqa: F401
from user.models.guest_message_reply_model import GuestMessageReplyModel  # noqa: F401


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()

def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()

async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()

def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()