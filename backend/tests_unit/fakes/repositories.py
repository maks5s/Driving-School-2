"""In-memory fake repositories for unit testing."""
import random
from datetime import date as dt

from repositories.abstract import (
    AbstractUserRepository,
    AbstractStudentRepository,
    AbstractGroupRepository,
    AbstractCategoryTransmissionRepository,
    AbstractCabinetRepository,
    AbstractVehicleRepository,
    AbstractGroupScheduleRepository,
    AbstractPracticeScheduleRepository,
    AbstractTestingRepository,
)
from core.schemas.user import UserSchema, UserCreateInternalSchema, UserUpdateInternalSchema
from core.schemas.role import RoleSchema
from core.schemas.email_verification import EmailVerificationSchema, EmailVerificationCreateSchema
from core.schemas.instructor import (
    InstructorPaginatedReadSchema, InstructorDetailsSchema, InstructorQualificationSchema,
)
from core.schemas.cabinet import (
    CabinetSchema, CabinetCreateInternalSchema, CabinetUpdateSchema, CabinetPaginatedReadSchema,
)
from core.schemas.vehicle import (
    VehicleSchema, VehicleCreateInternalSchema, VehicleUpdateSchema, VehiclePaginatedReadSchema,
)
from core.schemas.group import (
    GroupSchema, GroupCreateInternalSchema, GroupUpdateSchema, GroupPaginatedReadSchema, GroupDetailsSchema,
    GroupPracticeStudySchema,
)
from core.schemas.practice_group_study import PracticeGroupStudySchema, PracticeGroupStudyCreateSchema
from core.schemas.category import (
    CategorySchema, CategoryCreateSchema, CategoryUpdateSchema, CategoryPaginatedReadSchema,
)
from core.schemas.transmission import (
    TransmissionSchema, TransmissionCreateSchema, TransmissionUpdateSchema, TransmissionPaginatedReadSchema,
)
from core.schemas.category_transmission import (
    CategoryTransmissionSchema, CategoryTransmissionCreateInternalSchema,
    CategoryTransmissionUpdateSchema, CategoryTransmissionPaginatedReadSchema,
    CategoryTransmissionDetailsSchema,
)
from core.schemas.instructor_category_transmission import (
    InstructorCategoryTransmissionSchema, InstructorCategoryTransmissionCreateSchema,
)
from core.schemas.study_request import (
    StudyRequestSchema, StudyRequestCreateSchema, StudyRequestUpdateSchema,
    StudyRequestPaginatedReadSchema,
)
from core.schemas.study_plan import StudyPlanSchema, StudyPlanCreateSchema, StudyPlanUpdateSchema
from core.schemas.student import StudentPaginatedReadSchema, StudentDetailsSchema
from core.schemas.group_schedule import GroupScheduleSchema, GroupScheduleCreateSchema, GroupScheduleUpdateSchema
from core.schemas.practice_schedule import (
    PracticeScheduleSchema, PracticeScheduleCreateSchema, PracticeScheduleUpdateSchema,
)
from core.schemas.testing import TestingSchema, TestingCreateSchema
from core.enums import StudyRequestStatus, GroupStudyStatus


class FakeCabinetRepository(AbstractCabinetRepository):
    def __init__(self):
        self._store: list[CabinetSchema] = []
        self._next_id = 1

    async def get_by_id(self, cabinet_id: int) -> CabinetSchema | None:
        return next((c for c in self._store if c.id == cabinet_id), None)

    async def get_by_name(self, name: str) -> CabinetSchema | None:
        return next((c for c in self._store if c.name.lower() == name.lower()), None)

    async def get_all_active(self) -> list[CabinetSchema]:
        return [c for c in self._store if c.is_active]

    async def get_all(self) -> list[CabinetSchema]:
        return list(self._store)

    async def create(self, data: CabinetCreateInternalSchema) -> CabinetSchema:
        cab = CabinetSchema(id=self._next_id, **data.model_dump())
        self._next_id += 1
        self._store.append(cab)
        return cab

    async def update(self, cabinet_id: int, data: CabinetUpdateSchema) -> CabinetSchema | None:
        for i, c in enumerate(self._store):
            if c.id == cabinet_id:
                updated = CabinetSchema(id=cabinet_id, **data.model_dump())
                self._store[i] = updated
                return updated
        return None

    async def delete(self, cabinet_id: int) -> bool:
        for i, c in enumerate(self._store):
            if c.id == cabinet_id:
                self._store.pop(i)
                return True
        return False

    async def get_max_active_capacity(self) -> int | None:
        active = [c for c in self._store if c.is_active]
        if not active:
            return None
        return max(c.capacity for c in active)

    async def get_cabinets_paginated(self, search, is_active, sort_order, page_size, page_number):
        items = list(self._store)
        if search:
            items = [c for c in items if search.lower() in c.name.lower()]
        if is_active is not None:
            items = [c for c in items if c.is_active == is_active]
        total = len(items)
        start = (page_number - 1) * page_size
        page = [CabinetPaginatedReadSchema(**c.model_dump()) for c in items[start:start + page_size]]
        return page, total


class FakeVehicleRepository(AbstractVehicleRepository):
    def __init__(self):
        self._store: list[VehicleSchema] = []
        self._next_id = 1

    async def get_by_id(self, vehicle_id: int) -> VehicleSchema | None:
        return next((v for v in self._store if v.id == vehicle_id), None)

    async def get_by_license_plate(self, license_plate: str) -> VehicleSchema | None:
        return next((v for v in self._store if v.license_plate.lower() == license_plate.lower()), None)

    async def get_all_by_category_transmission(self, category_id, transmission_id):
        return [v for v in self._store if v.category_id == category_id and v.transmission_id == transmission_id]

    async def get_all_active(self) -> list[VehicleSchema]:
        return [v for v in self._store if v.is_active]

    async def get_all(self) -> list[VehicleSchema]:
        return list(self._store)

    async def create(self, data: VehicleCreateInternalSchema) -> VehicleSchema:
        v = VehicleSchema(id=self._next_id, **data.model_dump())
        self._next_id += 1
        self._store.append(v)
        return v

    async def update(self, vehicle_id: int, data: VehicleUpdateSchema) -> VehicleSchema | None:
        for i, v in enumerate(self._store):
            if v.id == vehicle_id:
                updated = VehicleSchema(
                    id=vehicle_id,
                    category_id=v.category_id,
                    transmission_id=v.transmission_id,
                    **data.model_dump(),
                )
                self._store[i] = updated
                return updated
        return None

    async def delete(self, vehicle_id: int) -> bool:
        for i, v in enumerate(self._store):
            if v.id == vehicle_id:
                self._store.pop(i)
                return True
        return False

    async def get_all_active_by_category_transmission(self, category_id, transmission_id):
        return [v for v in self._store if v.is_active and v.category_id == category_id and v.transmission_id == transmission_id]

    async def get_vehicles_paginated(self, search, category_id, transmission_id, is_active, sort_by, sort_order, page_size, page_number):
        items = list(self._store)
        if is_active is not None:
            items = [v for v in items if v.is_active == is_active]
        total = len(items)
        start = (page_number - 1) * page_size
        page = [
            VehiclePaginatedReadSchema(**v.model_dump(), category_transmission_name="TestCat Manual")
            for v in items[start:start + page_size]
        ]
        return page, total


class FakeUserRepository(AbstractUserRepository):
    def __init__(self):
        self._users: list[UserSchema] = []
        self._roles: list[RoleSchema] = [
            RoleSchema(id=1, name="admin"),
            RoleSchema(id=2, name="student"),
            RoleSchema(id=3, name="instructor"),
        ]
        self._verifications: list[EmailVerificationSchema] = []
        self._instructor_qualifications: list[InstructorCategoryTransmissionSchema] = []
        self._next_user_id = 1
        self._next_verification_id = 1

    async def get_by_id(self, user_id: int) -> UserSchema | None:
        return next((u for u in self._users if u.id == user_id), None)

    async def get_by_email(self, email: str) -> UserSchema | None:
        return next((u for u in self._users if u.email == email), None)

    async def get_all(self) -> list[UserSchema]:
        return list(self._users)

    async def get_all_by_role_id(self, role_id: int) -> list[UserSchema]:
        return [u for u in self._users if u.role_id == role_id]

    async def get_all_active_by_role_id(self, role_id: int) -> list[UserSchema]:
        return [u for u in self._users if u.role_id == role_id and u.is_active]

    async def get_all_verified_by_role_id(self, role_id: int) -> list[UserSchema]:
        return [u for u in self._users if u.role_id == role_id and u.is_email_verified]

    async def create(self, data: UserCreateInternalSchema) -> UserSchema:
        user = UserSchema(id=self._next_user_id, **data.model_dump())
        self._next_user_id += 1
        self._users.append(user)
        return user

    async def update(self, user_id: int, data: UserUpdateInternalSchema) -> UserSchema | None:
        for i, u in enumerate(self._users):
            if u.id == user_id:
                updated = UserSchema(id=user_id, role_id=u.role_id, **data.model_dump())
                self._users[i] = updated
                return updated
        return None

    async def delete(self, user_id: int) -> bool:
        for i, u in enumerate(self._users):
            if u.id == user_id:
                self._users.pop(i)
                return True
        return False

    async def get_role_by_id(self, role_id: int) -> RoleSchema | None:
        return next((r for r in self._roles if r.id == role_id), None)

    async def get_role_by_name(self, name: str) -> RoleSchema | None:
        return next((r for r in self._roles if r.name == name), None)

    async def get_all_roles(self) -> list[RoleSchema]:
        return list(self._roles)

    async def get_verification_by_id(self, verification_id: int) -> EmailVerificationSchema | None:
        return next((v for v in self._verifications if v.id == verification_id), None)

    async def get_verification_by_token(self, token: str) -> EmailVerificationSchema | None:
        return next((v for v in self._verifications if v.token == token), None)

    async def get_last_verification_by_user(self, user_id: int) -> EmailVerificationSchema | None:
        user_verifs = [v for v in self._verifications if v.user_id == user_id]
        if not user_verifs:
            return None
        return max(user_verifs, key=lambda v: v.issue_at)

    async def create_verification(self, data: EmailVerificationCreateSchema) -> EmailVerificationSchema:
        v = EmailVerificationSchema(id=self._next_verification_id, **data.model_dump())
        self._next_verification_id += 1
        self._verifications.append(v)
        return v

    async def delete_verification(self, verification_id: int) -> bool:
        for i, v in enumerate(self._verifications):
            if v.id == verification_id:
                self._verifications.pop(i)
                return True
        return False

    async def delete_verifications_by_user(self, user_id: int) -> None:
        self._verifications = [v for v in self._verifications if v.user_id != user_id]

    async def get_instructors_paginated(self, instructor_role_id, search, category_id, transmission_id, sort_by, sort_order, page_size, page_number):
        items = [u for u in self._users if u.role_id == instructor_role_id]
        total = len(items)
        start = (page_number - 1) * page_size
        page = [
            InstructorPaginatedReadSchema(
                instructor_id=u.id,
                email=u.email,
                first_name=u.first_name,
                last_name=u.last_name,
                patronymic=u.patronymic,
                birthday=u.birthday,
                is_active=u.is_active,
                is_email_verified=u.is_email_verified,
            )
            for u in items[start:start + page_size]
        ]
        return page, total

    async def get_instructor_with_qualifications(self, instructor_id: int) -> InstructorDetailsSchema | None:
        user = await self.get_by_id(instructor_id)
        if not user:
            return None
        qualifications = [
            InstructorQualificationSchema(
                category_id=q.category_id,
                transmission_id=q.transmission_id,
                category_transmission_name=f"Cat{q.category_id} Trans{q.transmission_id}",
            )
            for q in self._instructor_qualifications
            if q.instructor_id == instructor_id
        ]
        return InstructorDetailsSchema(
            instructor_id=user.id,
            email=user.email,
            first_name=user.first_name,
            last_name=user.last_name,
            patronymic=user.patronymic,
            birthday=user.birthday,
            is_active=user.is_active,
            is_email_verified=user.is_email_verified,
            qualifications=qualifications,
        )

    async def get_instructors_by_qualification(self, instructor_role_id, category_id, transmission_id):
        qualified_ids = {
            q.instructor_id for q in self._instructor_qualifications
            if q.category_id == category_id and q.transmission_id == transmission_id
        }
        return [u for u in self._users if u.role_id == instructor_role_id and u.id in qualified_ids]

    async def get_instructors_by_category(self, instructor_role_id: int, category_id: int) -> list[UserSchema]:
        qualified_ids = {
            q.instructor_id for q in self._instructor_qualifications
            if q.category_id == category_id
        }
        return [u for u in self._users if u.role_id == instructor_role_id and u.id in qualified_ids]


class FakeCategoryTransmissionRepository(AbstractCategoryTransmissionRepository):
    def __init__(self):
        self._categories: list[CategorySchema] = []
        self._transmissions: list[TransmissionSchema] = []
        self._category_transmissions: list[CategoryTransmissionSchema] = []
        self._instructor_qualifications: list[InstructorCategoryTransmissionSchema] = []
        self._next_cat_id = 1
        self._next_trans_id = 1

    # --- Category ---

    async def get_category_by_id(self, category_id: int) -> CategorySchema | None:
        return next((c for c in self._categories if c.id == category_id), None)

    async def get_category_by_name(self, name: str) -> CategorySchema | None:
        return next((c for c in self._categories if c.name.lower() == name.lower()), None)

    async def get_all_categories(self) -> list[CategorySchema]:
        return list(self._categories)

    async def get_active_categories(self) -> list[CategorySchema]:
        return list(self._categories)

    async def create_category(self, data: CategoryCreateSchema) -> CategorySchema:
        cat = CategorySchema(id=self._next_cat_id, **data.model_dump())
        self._next_cat_id += 1
        self._categories.append(cat)
        return cat

    async def update_category(self, category_id: int, data: CategoryUpdateSchema) -> CategorySchema | None:
        for i, c in enumerate(self._categories):
            if c.id == category_id:
                updated = CategorySchema(id=category_id, **data.model_dump())
                self._categories[i] = updated
                return updated
        return None

    async def delete_category(self, category_id: int) -> bool:
        for i, c in enumerate(self._categories):
            if c.id == category_id:
                self._categories.pop(i)
                return True
        return False

    # --- Transmission ---

    async def get_transmission_by_id(self, transmission_id: int) -> TransmissionSchema | None:
        return next((t for t in self._transmissions if t.id == transmission_id), None)

    async def get_transmission_by_name(self, name: str) -> TransmissionSchema | None:
        return next((t for t in self._transmissions if t.name.lower() == name.lower()), None)

    async def get_all_transmissions(self) -> list[TransmissionSchema]:
        return list(self._transmissions)

    async def get_active_transmissions(self) -> list[TransmissionSchema]:
        return list(self._transmissions)

    async def create_transmission(self, data: TransmissionCreateSchema) -> TransmissionSchema:
        trans = TransmissionSchema(id=self._next_trans_id, **data.model_dump())
        self._next_trans_id += 1
        self._transmissions.append(trans)
        return trans

    async def update_transmission(self, transmission_id: int, data: TransmissionUpdateSchema) -> TransmissionSchema | None:
        for i, t in enumerate(self._transmissions):
            if t.id == transmission_id:
                updated = TransmissionSchema(id=transmission_id, **data.model_dump())
                self._transmissions[i] = updated
                return updated
        return None

    async def delete_transmission(self, transmission_id: int) -> bool:
        for i, t in enumerate(self._transmissions):
            if t.id == transmission_id:
                self._transmissions.pop(i)
                return True
        return False

    # --- CategoryTransmission ---

    async def get_by_ids(self, category_id: int, transmission_id: int) -> CategoryTransmissionSchema | None:
        return next(
            (ct for ct in self._category_transmissions
             if ct.category_id == category_id and ct.transmission_id == transmission_id),
            None,
        )

    async def get_all_by_category(self, category_id: int) -> list[CategoryTransmissionSchema]:
        return [ct for ct in self._category_transmissions if ct.category_id == category_id]

    async def get_all_active(self) -> list[CategoryTransmissionSchema]:
        return [ct for ct in self._category_transmissions if ct.is_active]

    async def get_all(self) -> list[CategoryTransmissionSchema]:
        return list(self._category_transmissions)

    async def create(self, data: CategoryTransmissionCreateInternalSchema) -> CategoryTransmissionSchema:
        ct = CategoryTransmissionSchema(**data.model_dump())
        self._category_transmissions.append(ct)
        return ct

    async def update(self, category_id, transmission_id, data: CategoryTransmissionUpdateSchema) -> CategoryTransmissionSchema | None:
        for i, ct in enumerate(self._category_transmissions):
            if ct.category_id == category_id and ct.transmission_id == transmission_id:
                updated = CategoryTransmissionSchema(
                    category_id=category_id,
                    transmission_id=transmission_id,
                    **data.model_dump(),
                )
                self._category_transmissions[i] = updated
                return updated
        return None

    async def delete(self, category_id: int, transmission_id: int) -> bool:
        for i, ct in enumerate(self._category_transmissions):
            if ct.category_id == category_id and ct.transmission_id == transmission_id:
                self._category_transmissions.pop(i)
                return True
        return False

    # --- InstructorCategoryTransmission ---

    async def get_instructor_qualification(self, instructor_id, category_id, transmission_id) -> InstructorCategoryTransmissionSchema | None:
        return next(
            (q for q in self._instructor_qualifications
             if q.instructor_id == instructor_id and q.category_id == category_id and q.transmission_id == transmission_id),
            None,
        )

    async def get_instructor_qualifications(self, instructor_id: int) -> list[InstructorCategoryTransmissionSchema]:
        return [q for q in self._instructor_qualifications if q.instructor_id == instructor_id]

    async def create_instructor_qualification(self, data: InstructorCategoryTransmissionCreateSchema) -> InstructorCategoryTransmissionSchema:
        q = InstructorCategoryTransmissionSchema(**data.model_dump())
        self._instructor_qualifications.append(q)
        return q

    async def delete_instructor_qualification(self, instructor_id, category_id, transmission_id) -> bool:
        for i, q in enumerate(self._instructor_qualifications):
            if q.instructor_id == instructor_id and q.category_id == category_id and q.transmission_id == transmission_id:
                self._instructor_qualifications.pop(i)
                return True
        return False

    # --- Paginated ---

    async def get_categories_paginated(self, search, sort_order, page_size, page_number):
        items = list(self._categories)
        total = len(items)
        start = (page_number - 1) * page_size
        page = [CategoryPaginatedReadSchema(**c.model_dump()) for c in items[start:start + page_size]]
        return page, total

    async def get_transmissions_paginated(self, search, sort_order, page_size, page_number):
        items = list(self._transmissions)
        total = len(items)
        start = (page_number - 1) * page_size
        page = [TransmissionPaginatedReadSchema(**t.model_dump()) for t in items[start:start + page_size]]
        return page, total

    async def get_category_transmissions_paginated(self, search, is_active, sort_order, page_size, page_number):
        items = list(self._category_transmissions)
        if is_active is not None:
            items = [ct for ct in items if ct.is_active == is_active]
        total = len(items)
        start = (page_number - 1) * page_size
        page = []
        for ct in items[start:start + page_size]:
            cat = await self.get_category_by_id(ct.category_id)
            trans = await self.get_transmission_by_id(ct.transmission_id)
            page.append(CategoryTransmissionPaginatedReadSchema(
                category_id=ct.category_id,
                transmission_id=ct.transmission_id,
                category_transmission_name=f"{cat.name if cat else '?'} {trans.name if trans else '?'}",
                theory_lessons_amount=cat.theory_lessons_amount if cat else 20,
                theory_lesson_duration=cat.theory_lesson_duration if cat else None,
                age_to_get=cat.age_to_get if cat else 18,
                practice_lessons_amount=ct.practice_lessons_amount,
                practice_lesson_duration=ct.practice_lesson_duration,
                is_active=ct.is_active,
            ))
        return page, total

    async def get_category_transmission_details(self, category_id: int, transmission_id: int) -> CategoryTransmissionDetailsSchema | None:
        ct = await self.get_by_ids(category_id, transmission_id)
        if not ct:
            return None
        cat = await self.get_category_by_id(category_id)
        trans = await self.get_transmission_by_id(transmission_id)
        return CategoryTransmissionDetailsSchema(
            category_id=category_id,
            transmission_id=transmission_id,
            category_transmission_name=f"{cat.name if cat else '?'} {trans.name if trans else '?'}",
            theory_lessons_amount=cat.theory_lessons_amount if cat else 20,
            theory_lesson_duration=cat.theory_lesson_duration if cat else None,
            age_to_get=cat.age_to_get if cat else 18,
            practice_lessons_amount=ct.practice_lessons_amount,
            practice_lesson_duration=ct.practice_lesson_duration,
            is_active=ct.is_active,
            description=ct.description,
        )


class FakeGroupRepository(AbstractGroupRepository):
    def __init__(self):
        self._groups: list[GroupSchema] = []
        self._practice_studies: list[PracticeGroupStudySchema] = []
        self._student_counts: dict[int, int] = {}
        self._next_id = 1

    async def get_by_id(self, group_id: int) -> GroupSchema | None:
        return next((g for g in self._groups if g.id == group_id), None)

    async def get_by_name(self, name: str) -> GroupSchema | None:
        return next((g for g in self._groups if g.name.lower() == name.lower()), None)

    async def get_all_by_instructor(self, instructor_id: int) -> list[GroupSchema]:
        return [g for g in self._groups if g.instructor_id == instructor_id]

    async def get_all_by_status(self, status: GroupStudyStatus) -> list[GroupSchema]:
        return [g for g in self._groups if g.study_status == status]

    async def get_all(self) -> list[GroupSchema]:
        return list(self._groups)

    async def create(self, data: GroupCreateInternalSchema) -> GroupSchema:
        group = GroupSchema(id=self._next_id, **data.model_dump())
        self._next_id += 1
        self._groups.append(group)
        return group

    async def update(self, group_id: int, data: GroupUpdateSchema) -> GroupSchema | None:
        for i, g in enumerate(self._groups):
            if g.id == group_id:
                updated = GroupSchema(
                    id=group_id,
                    category_id=g.category_id,
                    created_date=g.created_date,
                    theory_lessons_amount=g.theory_lessons_amount,
                    theory_lesson_duration=g.theory_lesson_duration,
                    max_students=data.max_students if data.max_students is not None else g.max_students,
                    name=data.name,
                    instructor_id=data.instructor_id,
                    study_status=data.study_status,
                )
                self._groups[i] = updated
                return updated
        return None

    async def update_study_status(self, group_id: int, study_status: GroupStudyStatus) -> GroupSchema | None:
        for i, g in enumerate(self._groups):
            if g.id == group_id:
                updated = GroupSchema(**{**g.model_dump(), "study_status": study_status})
                self._groups[i] = updated
                return updated
        return None

    async def get_created_by_category_and_transmission(self, category_id: int, transmission_id: int) -> list[GroupSchema]:
        transmission_group_ids = {ps.group_id for ps in self._practice_studies if ps.transmission_id == transmission_id}
        return [
            g for g in self._groups
            if g.category_id == category_id
            and g.study_status == GroupStudyStatus.CREATED
            and g.id in transmission_group_ids
            and self._student_counts.get(g.id, 0) < g.max_students
        ]

    async def count_students_by_group(self, group_id: int) -> int:
        return self._student_counts.get(group_id, 0)

    async def delete(self, group_id: int) -> bool:
        for i, g in enumerate(self._groups):
            if g.id == group_id:
                self._groups.pop(i)
                return True
        return False

    async def get_practice_study_by_ids(self, group_id, transmission_id) -> PracticeGroupStudySchema | None:
        return next(
            (ps for ps in self._practice_studies if ps.group_id == group_id and ps.transmission_id == transmission_id),
            None,
        )

    async def get_practice_studies_by_group(self, group_id: int) -> list[PracticeGroupStudySchema]:
        return [ps for ps in self._practice_studies if ps.group_id == group_id]

    async def create_practice_study(self, data: PracticeGroupStudyCreateSchema) -> PracticeGroupStudySchema:
        ps = PracticeGroupStudySchema(**data.model_dump())
        self._practice_studies.append(ps)
        return ps

    async def delete_practice_study(self, group_id: int, transmission_id: int) -> bool:
        for i, ps in enumerate(self._practice_studies):
            if ps.group_id == group_id and ps.transmission_id == transmission_id:
                self._practice_studies.pop(i)
                return True
        return False

    async def get_groups_paginated(self, search, category_id, study_status, only_without_schedule, sort_order, page_size, page_number):
        items = list(self._groups)
        total = len(items)
        start = (page_number - 1) * page_size
        page = [
            GroupPaginatedReadSchema(
                id=g.id,
                name=g.name,
                category_name=f"Cat{g.category_id}",
                created_date=g.created_date,
                study_status=g.study_status,
                needs_schedule=False,
                max_students=g.max_students,
                current_students_count=self._student_counts.get(g.id, 0),
            )
            for g in items[start:start + page_size]
        ]
        return page, total

    async def get_group_with_practice_studies(self, group_id: int) -> GroupDetailsSchema | None:
        group = await self.get_by_id(group_id)
        if not group:
            return None
        studies = await self.get_practice_studies_by_group(group_id)
        return GroupDetailsSchema(
            id=group.id,
            name=group.name,
            category_name=f"Cat{group.category_id}",
            created_date=group.created_date,
            study_status=group.study_status,
            needs_schedule=False,
            max_students=group.max_students,
            current_students_count=self._student_counts.get(group.id, 0),
            theory_lessons_amount=group.theory_lessons_amount,
            theory_lesson_duration=group.theory_lesson_duration,
            practice_studies=[
                GroupPracticeStudySchema(
                    transmission_id=ps.transmission_id,
                    transmission_name=f"Trans{ps.transmission_id}",
                    practice_lessons_amount=ps.practice_lessons_amount,
                    practice_lesson_duration=ps.practice_lesson_duration,
                )
                for ps in studies
            ],
        )


class FakeStudentRepository(AbstractStudentRepository):
    def __init__(self):
        self._study_requests: list[StudyRequestSchema] = []
        self._study_plans: list[StudyPlanSchema] = []
        self._next_request_id = 1
        self._next_plan_id = 1

    async def get_request_by_id(self, request_id: int) -> StudyRequestSchema | None:
        return next((r for r in self._study_requests if r.id == request_id), None)

    async def get_requests_by_student(self, student_id: int) -> list[StudyRequestSchema]:
        return [r for r in self._study_requests if r.student_id == student_id]

    async def get_pending_request_by_student(self, student_id: int) -> StudyRequestSchema | None:
        return next(
            (r for r in self._study_requests
             if r.student_id == student_id and r.request_status == StudyRequestStatus.PENDING),
            None,
        )

    async def get_accepted_request_by_student_category_transmission(self, student_id, category_id, transmission_id) -> StudyRequestSchema | None:
        return next(
            (r for r in self._study_requests
             if r.student_id == student_id
             and r.category_id == category_id
             and r.transmission_id == transmission_id
             and r.request_status == StudyRequestStatus.ACCEPTED),
            None,
        )

    async def get_requests_by_status(self, status: StudyRequestStatus) -> list[StudyRequestSchema]:
        return [r for r in self._study_requests if r.request_status == status]

    async def get_all_requests(self) -> list[StudyRequestSchema]:
        return list(self._study_requests)

    async def create_request(self, data: StudyRequestCreateSchema) -> StudyRequestSchema:
        r = StudyRequestSchema(id=self._next_request_id, **data.model_dump())
        self._next_request_id += 1
        self._study_requests.append(r)
        return r

    async def update_request(self, request_id: int, data: StudyRequestUpdateSchema) -> StudyRequestSchema | None:
        for i, r in enumerate(self._study_requests):
            if r.id == request_id:
                updated = StudyRequestSchema(
                    id=request_id,
                    student_id=r.student_id,
                    category_id=r.category_id,
                    transmission_id=r.transmission_id,
                    request_status=data.request_status,
                )
                self._study_requests[i] = updated
                return updated
        return None

    async def delete_request(self, request_id: int) -> bool:
        for i, r in enumerate(self._study_requests):
            if r.id == request_id:
                self._study_requests.pop(i)
                return True
        return False

    async def get_plan_by_id(self, plan_id: int) -> StudyPlanSchema | None:
        return next((p for p in self._study_plans if p.id == plan_id), None)

    async def get_plan_by_student_and_group(self, student_id, group_id) -> StudyPlanSchema | None:
        return next((p for p in self._study_plans if p.student_id == student_id and p.group_id == group_id), None)

    async def get_plan_by_student_category_transmission(self, student_id, category_id, transmission_id) -> StudyPlanSchema | None:
        return next(
            (p for p in self._study_plans
             if p.student_id == student_id and p.category_id == category_id and p.transmission_id == transmission_id),
            None,
        )

    async def get_not_finished_plan_by_student(self, student_id: int) -> StudyPlanSchema | None:
        return next((p for p in self._study_plans if p.student_id == student_id and not p.passed_practice), None)

    async def get_plans_by_student(self, student_id: int) -> list[StudyPlanSchema]:
        return [p for p in self._study_plans if p.student_id == student_id]

    async def get_plans_by_group(self, group_id: int) -> list[StudyPlanSchema]:
        return [p for p in self._study_plans if p.group_id == group_id]

    async def get_all_plans(self) -> list[StudyPlanSchema]:
        return list(self._study_plans)

    async def create_plan(self, data: StudyPlanCreateSchema) -> StudyPlanSchema:
        p = StudyPlanSchema(id=self._next_plan_id, **data.model_dump())
        self._next_plan_id += 1
        self._study_plans.append(p)
        return p

    async def update_plan(self, plan_id: int, data: StudyPlanUpdateSchema) -> StudyPlanSchema | None:
        for i, p in enumerate(self._study_plans):
            if p.id == plan_id:
                updated = StudyPlanSchema(
                    id=plan_id,
                    student_id=p.student_id,
                    category_id=p.category_id,
                    transmission_id=p.transmission_id,
                    group_id=p.group_id,
                    passed_theory=data.passed_theory,
                    passed_practice=data.passed_practice,
                )
                self._study_plans[i] = updated
                return updated
        return None

    async def delete_plan(self, plan_id: int) -> bool:
        for i, p in enumerate(self._study_plans):
            if p.id == plan_id:
                self._study_plans.pop(i)
                return True
        return False

    async def get_students_paginated(self, student_role_id, search, category_id, transmission_id, is_studying, only_without_schedule, sort_by, sort_order, page_size, page_number):
        return [], 0

    async def get_student_with_plans(self, student_id: int) -> StudentDetailsSchema | None:
        return None

    async def get_requests_paginated(self, request_status, page_size, page_number):
        items = list(self._study_requests)
        if request_status is not None:
            items = [r for r in items if r.request_status == request_status]
        total = len(items)
        start = (page_number - 1) * page_size
        page = [
            StudyRequestPaginatedReadSchema(
                **r.model_dump(),
                email="student@example.com",
                student_initials="Test Student",
                category_transmission_name="B Manual",
            )
            for r in items[start:start + page_size]
        ]
        return page, total


class FakeGroupScheduleRepository(AbstractGroupScheduleRepository):
    def __init__(self):
        self._store: list[GroupScheduleSchema] = []
        self._next_id = 1

    async def get_by_id(self, schedule_id: int) -> GroupScheduleSchema | None:
        return next((s for s in self._store if s.id == schedule_id), None)

    async def get_all_by_group(self, group_id: int) -> list[GroupScheduleSchema]:
        return [s for s in self._store if s.group_id == group_id]

    async def get_all_by_instructor(self, instructor_id: int) -> list[GroupScheduleSchema]:
        return [s for s in self._store if s.instructor_id == instructor_id]

    async def get_all_by_date(self, date: dt) -> list[GroupScheduleSchema]:
        return [s for s in self._store if s.date == date]

    async def get_all_by_cabinet(self, cabinet_id: int) -> list[GroupScheduleSchema]:
        return [s for s in self._store if s.cabinet_id == cabinet_id]

    async def get_all(self) -> list[GroupScheduleSchema]:
        return list(self._store)

    async def create(self, data: GroupScheduleCreateSchema) -> GroupScheduleSchema:
        s = GroupScheduleSchema(id=self._next_id, **data.model_dump())
        self._next_id += 1
        self._store.append(s)
        return s

    async def update(self, schedule_id: int, data: GroupScheduleUpdateSchema) -> GroupScheduleSchema | None:
        for i, s in enumerate(self._store):
            if s.id == schedule_id:
                updated = GroupScheduleSchema(
                    id=schedule_id,
                    group_id=s.group_id,
                    **data.model_dump(),
                )
                self._store[i] = updated
                return updated
        return None

    async def delete(self, schedule_id: int) -> bool:
        for i, s in enumerate(self._store):
            if s.id == schedule_id:
                self._store.pop(i)
                return True
        return False

    async def get_by_instructor_and_cabinets_in_date_range(self, start_date, end_date, instructor_id, cabinet_ids):
        return [
            s for s in self._store
            if start_date <= s.date <= end_date
            and (s.instructor_id == instructor_id or s.cabinet_id in cabinet_ids)
        ]

    async def get_by_instructor_in_date_range(self, start_date, end_date, instructor_id):
        return [s for s in self._store if start_date <= s.date <= end_date and s.instructor_id == instructor_id]

    async def get_by_student_in_date_range(self, start_date, end_date, student_id):
        return []

    async def get_by_group_in_date_range(self, start_date, end_date, group_id):
        return [s for s in self._store if start_date <= s.date <= end_date and s.group_id == group_id]

    async def get_by_cabinet_in_date_range(self, start_date, end_date, cabinet_id):
        return [s for s in self._store if start_date <= s.date <= end_date and s.cabinet_id == cabinet_id]


class FakePracticeScheduleRepository(AbstractPracticeScheduleRepository):
    def __init__(self):
        self._store: list[PracticeScheduleSchema] = []
        self._next_id = 1

    async def get_by_id(self, schedule_id: int) -> PracticeScheduleSchema | None:
        return next((s for s in self._store if s.id == schedule_id), None)

    async def get_all_by_student(self, student_id: int) -> list[PracticeScheduleSchema]:
        return [s for s in self._store if s.student_id == student_id]

    async def get_all_by_instructor(self, instructor_id: int) -> list[PracticeScheduleSchema]:
        return [s for s in self._store if s.instructor_id == instructor_id]

    async def get_all_by_vehicle(self, vehicle_id: int) -> list[PracticeScheduleSchema]:
        return [s for s in self._store if s.vehicle_id == vehicle_id]

    async def get_all_by_date(self, date: dt) -> list[PracticeScheduleSchema]:
        return [s for s in self._store if s.date == date]

    async def get_all(self) -> list[PracticeScheduleSchema]:
        return list(self._store)

    async def get_last_practice_schedule_by_student_category_transmission(self, student_id, category_id, transmission_id) -> PracticeScheduleSchema | None:
        # We attach category_id and transmission_id via vehicle lookup (simplified: just filter by student_id)
        matches = [s for s in self._store if s.student_id == student_id]
        if not matches:
            return None
        return max(matches, key=lambda s: s.date)

    async def create(self, data: PracticeScheduleCreateSchema) -> PracticeScheduleSchema:
        s = PracticeScheduleSchema(id=self._next_id, **data.model_dump())
        self._next_id += 1
        self._store.append(s)
        return s

    async def update(self, schedule_id: int, data: PracticeScheduleUpdateSchema) -> PracticeScheduleSchema | None:
        for i, s in enumerate(self._store):
            if s.id == schedule_id:
                updated = PracticeScheduleSchema(id=schedule_id, student_id=s.student_id, **data.model_dump())
                self._store[i] = updated
                return updated
        return None

    async def delete(self, schedule_id: int) -> bool:
        for i, s in enumerate(self._store):
            if s.id == schedule_id:
                self._store.pop(i)
                return True
        return False

    async def get_by_instructor_in_date_range(self, start_date, end_date, instructor_id):
        return [s for s in self._store if start_date <= s.date <= end_date and s.instructor_id == instructor_id]

    async def get_by_student_in_date_range(self, start_date, end_date, student_id):
        return [s for s in self._store if start_date <= s.date <= end_date and s.student_id == student_id]

    async def get_by_vehicle_in_date_range(self, start_date, end_date, vehicle_id):
        return [s for s in self._store if start_date <= s.date <= end_date and s.vehicle_id == vehicle_id]

    async def get_by_instructor_and_vehicles_in_date_range(self, start_date, end_date, instructor_id, vehicle_ids):
        return [
            s for s in self._store
            if start_date <= s.date <= end_date
            and (s.instructor_id == instructor_id or s.vehicle_id in vehicle_ids)
        ]

    async def get_all_by_student_and_category_transmission(self, student_id, category_id, transmission_id):
        return [s for s in self._store if s.student_id == student_id]


class FakeTestingRepository(AbstractTestingRepository):
    def __init__(self):
        self._store: list[TestingSchema] = []

    async def create_bulk(self, items: list[TestingCreateSchema]) -> list[TestingSchema]:
        result = []
        for i, item in enumerate(items):
            t = TestingSchema(id=i + 1, **item.model_dump())
            self._store.append(t)
            result.append(t)
        return result

    async def delete_all(self) -> None:
        self._store.clear()

    async def get_random(self, count: int) -> list[TestingSchema]:
        return random.sample(self._store, min(count, len(self._store)))
