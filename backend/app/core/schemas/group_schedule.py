from datetime import date as dt, time

from pydantic import BaseModel

from core.schemas.cabinet import CabinetSchema
from core.schemas.user import UserReadSchema


class GenerateGroupScheduleSchema(BaseModel):
    group_id: int
    start_date: dt
    end_date: dt
    schedules_per_day: int
    include_weekends: bool

    model_config = {"from_attributes": True}


class GroupScheduleBaseSchema(BaseModel):
    date: dt
    start_time: time
    end_time: time
    cabinet_id: int
    instructor_id: int

    model_config = {"from_attributes": True}


class GroupTimeSlotSchema(GroupScheduleBaseSchema):
    pass


class GetGroupScheduleParametersSchema(BaseModel):
    date: dt
    start_time: time | None
    cabinet_id: int | None
    instructor_id: int | None
    other_schedules: list[GroupTimeSlotSchema] | None

    model_config = {"from_attributes": True}


class GroupTimeSlotScheduleViewSchema(BaseModel):
    date: dt
    start_time: time
    end_time: time
    cabinet: CabinetSchema
    instructor: UserReadSchema

    model_config = {"from_attributes": True}


class FreeGroupScheduleParametersSchema(BaseModel):
    start_times: list[time]
    cabinets: list[CabinetSchema]
    instructors: list[UserReadSchema]

    model_config = {"from_attributes": True}


class GroupScheduleCreateSchema(GroupScheduleBaseSchema):
    group_id: int


class GroupScheduleUpdateSchema(GroupScheduleBaseSchema):
    pass


class GroupScheduleSchema(GroupScheduleCreateSchema):
    id: int


class GroupScheduleInstructorUpdateSchema(BaseModel):
    date: dt
    start_time: time
    end_time: time

    model_config = {"from_attributes": True}
