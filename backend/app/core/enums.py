import enum


class StudyRequestStatus(enum.Enum):
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    PENDING = "pending"


class GroupStudyStatus(enum.Enum):
    CREATED = "created"
    STUDYING = "studying"
    FINISHED = "finished"


class ScheduleEntityType(enum.Enum):
    STUDENT = "student"
    INSTRUCTOR = "instructor"
    GROUP = "group"
    CABINET = "cabinet"
    VEHICLE = "vehicle"


class ScheduleViewType(enum.Enum):
    WEEK = "week"
    MONTH = "month"


class ScheduleType(enum.Enum):
    GROUP = "group"
    PRACTICE = "practice"
