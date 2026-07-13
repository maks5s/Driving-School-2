from datetime import date as dt, time

from pydantic import BaseModel

from core.schemas.user import UserReadSchema
from core.schemas.vehicle import VehicleSchema


class PracticeScheduleBaseSchema(BaseModel):
    date: dt
    start_time: time
    end_time: time
    instructor_id: int
    vehicle_id: int

    model_config = {"from_attributes": True}


class PracticeTimeSlotSchema(PracticeScheduleBaseSchema):
    pass


class PracticeTimeSlotScheduleViewSchema(BaseModel):
    date: dt
    start_time: time
    end_time: time
    vehicle: VehicleSchema
    instructor: UserReadSchema

    model_config = {"from_attributes": True}


class GeneratePracticeScheduleSchema(BaseModel):
    study_plan_id: int
    start_date: dt
    end_date: dt
    schedules_per_day: int
    include_weekends: bool
    instructor_id: int

    model_config = {"from_attributes": True}


class GetPracticeScheduleParametersSchema(BaseModel):
    date: dt
    start_time: time | None
    vehicle_id: int | None
    instructor_id: int | None
    other_schedules: list[PracticeTimeSlotSchema] | None

    model_config = {"from_attributes": True}


class FreePracticeScheduleParametersSchema(BaseModel):
    start_times: list[time]
    vehicles: list[VehicleSchema]
    instructors: list[UserReadSchema]

    model_config = {"from_attributes": True}


class PracticeScheduleCreateSchema(PracticeScheduleBaseSchema):
    student_id: int


class PracticeScheduleUpdateSchema(PracticeScheduleBaseSchema):
    pass


class PracticeScheduleSchema(PracticeScheduleCreateSchema):
    id: int


class PracticeScheduleInstructorUpdateSchema(BaseModel):
    date: dt
    start_time: time
    end_time: time

    model_config = {"from_attributes": True}
