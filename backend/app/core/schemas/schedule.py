from datetime import date as dt, time, date

from pydantic import BaseModel, Field, model_validator

from core.enums import ScheduleViewType, ScheduleEntityType, ScheduleType
from core.schemas.cabinet import CabinetSchema
from core.schemas.user import UserReadSchema
from core.schemas.vehicle import VehicleSchema


class ScheduleGetSchema(BaseModel):
    view_type: ScheduleViewType = Field(ScheduleViewType.WEEK)
    start_date: date
    entity_type: ScheduleEntityType
    entity_id: int

    model_config = {"from_attributes": True}


class ScheduleExportSchema(BaseModel):
    entity_type: ScheduleEntityType
    entity_id: int
    start_date: date | None
    end_date: date | None
    study_plan_id: int | None
    export_all: bool = False

    model_config = {"from_attributes": True}

    @model_validator(mode="after")
    def validate_params(self) -> "ScheduleExportSchema":
        has_range = self.start_date is not None and self.end_date is not None

        if self.entity_type == ScheduleEntityType.STUDENT:
            if not has_range and not self.study_plan_id:
                raise ValueError(
                    "Для студента вкажіть діапазон дат або ідентифікатор навчального плану"
                )
        elif self.entity_type == ScheduleEntityType.GROUP:
            if not has_range and not self.export_all:
                raise ValueError(
                    "Для групи вкажіть діапазон дат або передайте export_all=true"
                )
        else:
            if not has_range:
                raise ValueError("Потрібен діапазон дат (start_date та end_date)")

        if has_range and self.start_date > self.end_date:
            raise ValueError("Початкова дата не може бути пізніше кінцевої")

        return self


class ScheduleViewSchema(BaseModel):
    schedule_type: ScheduleType
    id: int
    date: dt
    start_time: time
    end_time: time
    instructor: UserReadSchema
    duration: time
    is_editable: bool

    model_config = {"from_attributes": True}


class GroupScheduleViewSchema(ScheduleViewSchema):
    cabinet: CabinetSchema
    group_name: str


class PracticeScheduleViewSchema(ScheduleViewSchema):
    vehicle: VehicleSchema
    student_initials: str
