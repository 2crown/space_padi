from datetime import datetime, timezone
from typing import TYPE_CHECKING, Optional
from uuid import UUID, uuid4

import sqlalchemy.dialects.postgresql as pg
from sqlalchemy.orm import Mapped, mapped_column, relationship
from base import Base

if TYPE_CHECKING:
    from address.models.post_address import PostAddressModel
    from post.models.post_comment_model import PostCommentModel
    from post.models.post_model import PostModel
    from user.models.additional_preferences_model import UserAdditionalPreferencesModel
    from user.models.living_preferences_model import UserLivingPreferencesModel
    from user.models.student_user_record_model import StudentUserModel
    from user.models.social_and_personal_preferences_model import UserSocialPersonalPreferencesModel
    from user.models.user_address_model import UserAddressModel
    from user.models.user_attributes_model import UserAttributesModel
    from user.models.user_financial_information_model import UserFinancialInformationModel
    from user.models.user_images_model import UserImageUrlModel
    from user.models.user_lifestyle_prefrences_model import UserLifestylePreferencesModel
    from user.models.user_personal_info_model import UserPersonalInfoModel
    from user.models.user_references_model import UserReferencesModel
    from user.models.user_verification_documents import UserVrificatioDocumentModel
    from roles.role_model import RoleModel
    from user.models.indigenous_languages_model import IndigenousLanguagesModel
    from user.models.guest_message_reply_model import GuestMessageReplyModel


class UserModel(Base):
    __tablename__ = "user_accounts"

    id: Mapped[int] = mapped_column(
        pg.INTEGER,
        primary_key=True,
        index=True,
        nullable=False,
        autoincrement=True,
    )
    public_id: Mapped[UUID] = mapped_column(
        pg.UUID, index=True, nullable=False, unique=True, default=uuid4
    )
    first_name: Mapped[str] = mapped_column("first_name", pg.VARCHAR(225), nullable=False)
    middle_name: Mapped[Optional[str]] = mapped_column("middle_name", pg.VARCHAR(225), nullable=True)
    last_name: Mapped[str] = mapped_column("last_name", pg.VARCHAR(225), nullable=False)
    email: Mapped[str] = mapped_column("email", pg.VARCHAR(225), nullable=False, unique=True, index=True)
    hashed_password: Mapped[Optional[str]] = mapped_column(
        "hashed_password", pg.VARCHAR(225), nullable=True
    )
    active_access_token_id: Mapped[Optional[UUID]] = mapped_column(
        pg.UUID, nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        "created_at", pg.TIMESTAMP(timezone=True), default= lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        "updated_at", pg.TIMESTAMP(timezone=True), default= lambda: datetime.now(timezone.utc), onupdate= lambda: datetime.now(timezone.utc)
    )
    
    #relationships
    personal_info: Mapped[Optional["UserPersonalInfoModel"]] = relationship(
        back_populates="user_account",
        foreign_keys="UserPersonalInfoModel.user_account_id",
    )
    
    addresses: Mapped[list["UserAddressModel"]] = relationship(
        back_populates="user_account",
        foreign_keys="UserAddressModel.user_account_id",
    )
    
    student_records: Mapped[list["StudentUserModel"]] = relationship(
        back_populates="user_account",
        foreign_keys="StudentUserModel.user_account_id",
    )
    
    financial_information: Mapped[
        Optional["UserFinancialInformationModel"]
    ] = relationship(
        back_populates="user_account",
        foreign_keys="UserFinancialInformationModel.user_account_id",
    )
    
    lifestyle_preference: Mapped[
        Optional["UserLifestylePreferencesModel"]
    ] = relationship(
        back_populates="user_account",
        foreign_keys="UserLifestylePreferencesModel.user_account_id",
    )
    living_preference: Mapped[Optional["UserLivingPreferencesModel"]] = relationship(
        back_populates="user_account",
        foreign_keys="UserLivingPreferencesModel.user_account_id",
    )
    additional_preference: Mapped[
        Optional["UserAdditionalPreferencesModel"]
    ] = relationship(
        back_populates="user_account",
        foreign_keys="UserAdditionalPreferencesModel.user_account_id",
    )
    social_personal_preference: Mapped[
        Optional["UserSocialPersonalPreferencesModel"]
    ] = relationship(
        back_populates="user_account",
        foreign_keys="UserSocialPersonalPreferencesModel.user_account_id",
    )
    attributes: Mapped[Optional["UserAttributesModel"]] = relationship(
        back_populates="user_account",
        foreign_keys="UserAttributesModel.user_account_id",
    )
    references: Mapped[list["UserReferencesModel"]] = relationship(
        back_populates="user_account",
        foreign_keys="UserReferencesModel.user_account_id",
    )
    images: Mapped[list["UserImageUrlModel"]] = relationship(
        back_populates="user_account",
        foreign_keys="UserImageUrlModel.user_account_id",
    )
    verification_documents: Mapped[
        list["UserVrificatioDocumentModel"]
    ] = relationship(
        back_populates="user_account",
        foreign_keys="UserVrificatioDocumentModel.user_account_id",
    )
    posts: Mapped[list["PostModel"]] = relationship(
        back_populates="post_maker",
        foreign_keys="PostModel.post_maker_id",
    )
    post_addresses: Mapped[list["PostAddressModel"]] = relationship(
        back_populates="user",
        foreign_keys="PostAddressModel.user_id",
    )
    post_comments: Mapped[list["PostCommentModel"]] = relationship(
        back_populates="post_maker",
        foreign_keys="PostCommentModel.post_maker_id",
    )
    comments: Mapped[list["PostCommentModel"]] = relationship(
        back_populates="comment_maker",
        foreign_keys="PostCommentModel.comment_maker_id",
    )
    roles: Mapped[list["RoleModel"]] = relationship(
        secondary="role_users",
        back_populates="users",
    )
    
    indigenous_languages: Mapped[list["IndigenousLanguagesModel"]] = relationship(
        secondary="user_language_links",
        back_populates="users"
    )
    guest_messages: Mapped[list["GuestMessageReplyModel"]] = relationship(
        foreign_keys="GuestMessageReplyModel.reply_by_id",
        back_populates="replier"
    )
