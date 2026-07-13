from collections import defaultdict
from datetime import date, datetime, time, timedelta

from pulp import PULP_CBC_CMD, LpBinary, LpMinimize, LpProblem, LpStatus, LpVariable, lpSum, value

from core.schemas.group_schedule import GroupScheduleSchema
from core.schemas.practice_schedule import PracticeScheduleSchema, PracticeTimeSlotSchema

_DUMMY_DATE = date(2000, 1, 1)


def _time_add(t: time, delta: timedelta) -> time | None:
    result_dt = datetime.combine(_DUMMY_DATE, t) + delta
    if result_dt.date() != _DUMMY_DATE:
        return None
    return result_dt.time()


def _overlaps(start1: time, end1: time, start2: time, end2: time) -> bool:
    return start1 < end2 and end1 > start2


async def generate_practice_time_slots(
    start_date: date,
    end_date: date,
    working_start_time: time,
    working_end_time: time,
    schedule_duration: time,
    instructor_id: int,
    vehicle_ids: list[int],
    include_weekends: bool,
    group_existing: list[GroupScheduleSchema],
    practice_existing: list[PracticeScheduleSchema],
) -> list[PracticeTimeSlotSchema]:
    if start_date > end_date:
        raise ValueError("start_date must be <= end_date")
    if not vehicle_ids:
        raise ValueError("vehicle_ids must not be empty")

    duration = timedelta(
        hours=schedule_duration.hour,
        minutes=schedule_duration.minute,
        seconds=schedule_duration.second,
    )
    if not duration:
        raise ValueError("schedule_duration must be non-zero")

    test_end = _time_add(working_start_time, duration)
    if test_end is None or test_end > working_end_time:
        raise ValueError("schedule_duration exceeds working hours")

    instructor_busy: dict[date, list[tuple[time, time]]] = defaultdict(list)
    vehicle_busy: dict[tuple[date, int], list[tuple[time, time]]] = defaultdict(list)
    vehicle_ids_set = set(vehicle_ids)

    for sched in group_existing:
        if sched.instructor_id == instructor_id:
            instructor_busy[sched.date].append((sched.start_time, sched.end_time))

    for sched in practice_existing:
        if sched.instructor_id == instructor_id:
            instructor_busy[sched.date].append((sched.start_time, sched.end_time))
        if sched.vehicle_id in vehicle_ids_set:
            vehicle_busy[(sched.date, sched.vehicle_id)].append((sched.start_time, sched.end_time))

    slots: list[PracticeTimeSlotSchema] = []
    current_date = start_date

    while current_date <= end_date:
        if not include_weekends and current_date.weekday() >= 5:
            current_date += timedelta(days=1)
            continue

        day_instructor_blocks = instructor_busy.get(current_date, [])

        for vehicle_id in vehicle_ids:
            day_vehicle_blocks = vehicle_busy.get((current_date, vehicle_id), [])
            slot_start = working_start_time

            while True:
                slot_end = _time_add(slot_start, duration)
                if slot_end is None or slot_end > working_end_time:
                    break

                conflict = any(
                    _overlaps(slot_start, slot_end, bs, be)
                    for bs, be in day_instructor_blocks
                )
                if not conflict:
                    conflict = any(
                        _overlaps(slot_start, slot_end, bs, be)
                        for bs, be in day_vehicle_blocks
                    )

                if not conflict:
                    slots.append(PracticeTimeSlotSchema(
                        date=current_date,
                        start_time=slot_start,
                        end_time=slot_end,
                        vehicle_id=vehicle_id,
                        instructor_id=instructor_id
                    ))

                slot_start = slot_end

        current_date += timedelta(days=1)

    return slots


def generate_practice_schedule(
    time_slots: list[PracticeTimeSlotSchema],
    schedule_count: int,
    schedules_per_day: int,
) -> list[PracticeTimeSlotSchema]:
    if len(time_slots) < schedule_count:
        raise ValueError(
            f"Not enough time slots: {len(time_slots)} available, {schedule_count} required"
        )

    n = len(time_slots)
    date_to_indices: dict[date, list[int]] = defaultdict(list)
    timeslot_to_indices: dict[tuple[date, time], list[int]] = defaultdict(list)
    for i, slot in enumerate(time_slots):
        date_to_indices[slot.date].append(i)
        timeslot_to_indices[(slot.date, slot.start_time)].append(i)

    dates = list(date_to_indices.keys())

    prob = LpProblem("practice_schedule", LpMinimize)

    x = [LpVariable(f"x_{i}", cat=LpBinary) for i in range(n)]
    y = {d: LpVariable(f"y_{j}", cat=LpBinary) for j, d in enumerate(dates)}

    # Maximize distinct days used to spread lessons evenly
    prob += -lpSum(y[d] for d in dates)

    prob += lpSum(x) == schedule_count

    # At most one vehicle per time slot (student can't be in two vehicles at once)
    for indices in timeslot_to_indices.values():
        if len(indices) > 1:
            prob += lpSum(x[i] for i in indices) <= 1

    for d, indices in date_to_indices.items():
        day_sum = lpSum(x[i] for i in indices)
        prob += day_sum <= schedules_per_day
        prob += y[d] <= day_sum
        for i in indices:
            prob += y[d] >= x[i]

    prob.solve(PULP_CBC_CMD(msg=0))

    if LpStatus[prob.status] != "Optimal":
        raise ValueError(
            f"Could not generate schedule: solver status '{LpStatus[prob.status]}'"
        )

    return [time_slots[i] for i in range(n) if (value(x[i]) or 0) > 0.5]
