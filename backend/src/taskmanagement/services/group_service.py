from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from taskmanagement.models.group import Group
from taskmanagement.repositories.group_repository import GroupRepository
from taskmanagement.schemas.group import GroupCreate
from taskmanagement.core.id_generator import generate_group_id


class GroupService:

    @staticmethod
    def create_group(db:Session, group : GroupCreate):
        if GroupRepository.get_by_group_name(db,group.group_name):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Group Name already exists"
            )
        group_id = generate_group_id(db)

        new_group = Group(
            group_id=group_id,
            group_name=group.group_name
        )

        return GroupRepository.create(db,new_group)

    @staticmethod
    def get_all_groups(db: Session):
        return GroupRepository.get_all_group(db)