
from user.models.user_account_model import UserModel
from user.models.user_personal_info_model import UserPersonalInfoModel as PersonalInfo
from user.models.user_address_model import UserAddressModel
from address.models.local_government_model import LGAModel
from address.models.state_model import StateModel
from address.models.zone_model import ZoneModel


from sqlalchemy import desc, or_, select


all_users_query = select(UserModel).order_by(desc(UserModel.created_at))

def get_user_by_id_single_query(user_id: int):
    query = select(UserModel).where(UserModel.id == user_id)
    return query

def detailed_address(search_string:str):
    search_pattern = f"%{search_string}%"
    query = select(
                (UserModel.id).label('id'),
                (UserModel.first_name).label('first_name'), 
                (UserModel.middle_name).label('middle_name'), 
                (UserModel.last_name).label('last_name'),
                (UserModel.email).label('email'),
                (UserAddressModel.street).label('street'), 
                (UserAddressModel.city).label('city'),
                (PersonalInfo.DOB).label('DOB'),
                (PersonalInfo.telephone).label('telephone'), 
                (LGAModel.name).label('lga_name'),
                (StateModel.name).label('state_name'),
                (ZoneModel.name).label('zone_name') 
                ).join_from(UserModel, PersonalInfo).join_from(
                    UserModel,
                    UserAddressModel,
                    UserAddressModel.is_primary.is_(True),
                ).join_from(UserAddressModel, LGAModel).join_from(LGAModel, StateModel).join_from(StateModel, ZoneModel).where(
                     or_(
                          UserModel.first_name.ilike(search_pattern),
                          UserModel.last_name.ilike(search_pattern),
                          UserModel.middle_name.ilike(search_pattern),
                          )).order_by(UserModel.first_name)
    return query
    
all_detailed_address_query = select(
                (UserModel.id).label('id'),
                (UserModel.first_name).label('first_name'), 
                (UserModel.middle_name).label('middle_name'), 
                (UserModel.last_name).label('last_name'),
                (UserModel.email).label('email'),
                (PersonalInfo.DOB).label('DOB'),
                (PersonalInfo.telephone).label('telephone'),
                (UserAddressModel.street).label('street'), 
                (UserAddressModel.city).label('city'), 
                (LGAModel.name).label('lga_name'),
                (StateModel.name).label('state_name'),
                (ZoneModel.name).label('zone_name') 
                ).join_from(UserModel, PersonalInfo).join_from(
                    UserModel,
                    UserAddressModel,
                    UserAddressModel.is_primary.is_(True),
                ).join_from(UserAddressModel, LGAModel).join_from(LGAModel, StateModel).join_from(StateModel, ZoneModel).order_by(UserModel.first_name)


def get_user_by_id_query(user_id:int):
    query = select(
            (UserModel.id).label('id'),
            (UserModel.first_name).label('first_name'), 
            (UserModel.middle_name).label('middle_name'), 
            (UserModel.last_name).label('last_name'),
            (UserModel.email).label('email'),
            (PersonalInfo.DOB).label('DOB'),
            (PersonalInfo.telephone).label('telephone'),
            (UserAddressModel.street).label('street'), 
            (UserAddressModel.city).label('city'), 
            (LGAModel.name).label('lga_name'),
            (StateModel.name).label('state_name'),
            (ZoneModel.name).label('zone_name') 
            ).join_from(UserModel, PersonalInfo).join_from(
                UserModel,
                UserAddressModel,
                UserAddressModel.is_primary.is_(True),
            ).join_from(UserAddressModel, LGAModel).join_from(LGAModel, StateModel).join_from(StateModel, ZoneModel).where(UserModel.id == user_id)
    return query
