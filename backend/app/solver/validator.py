from collections import Counter

from app.models import AcademicData, Session


def validate_timetable(data: AcademicData, sessions: list[Session]):
    subjects = {subject.id: subject for subject in data.subjects}
    faculty = {teacher.id: teacher for teacher in data.faculty}
    rooms = {room.id: room for room in data.rooms}
    days = {day.id for day in data.days}
    period_index = {period.id: index for index, period in enumerate(data.periods)}
    required = {(r.batch_id, r.subject_id): r.sessions for r in data.requirements}
    available = {
        teacher.id: None if teacher.availability is None else {
            (slot.day_id, slot.period_id) for slot in teacher.availability
        }
        for teacher in data.faculty
    }
    occupancy = {key: set() for key in ("faculty", "batch", "room")}
    scheduled = Counter()
    violations = []

    for index, session in enumerate(sessions, start=1):
        pair = (session.batch_id, session.subject_id)
        subject = subjects.get(session.subject_id)
        teacher = faculty.get(session.faculty_id)
        room = rooms.get(session.room_id)
        if pair not in required:
            violations.append(f"Session {index}: unexpected batch and subject.")
        scheduled[pair] += 1
        if subject is None or teacher is None or subject.id not in teacher.subject_ids:
            violations.append(f"Session {index}: faculty is ineligible for the subject.")
        if subject is None or room is None or room.kind != subject.kind:
            violations.append(f"Session {index}: unsuitable room.")

        positions = [period_index.get(period_id) for period_id in session.period_ids]
        if session.day_id not in days or None in positions:
            violations.append(f"Session {index}: unknown day or period.")
            continue
        if subject is None or len(positions) != subject.duration or any(
            right != left + 1 or data.periods[left].end != data.periods[right].start
            for left, right in zip(positions, positions[1:])
        ):
            violations.append(f"Session {index}: incorrect duration or nonconsecutive periods.")

        allowed = available.get(session.faculty_id)
        for period_id in session.period_ids:
            time = (session.day_id, period_id)
            if allowed is not None and time not in allowed:
                violations.append(f"Session {index}: faculty is unavailable at {period_id}.")
            for key, resource in (("faculty", session.faculty_id), ("batch", session.batch_id), ("room", session.room_id)):
                allocation = (resource, *time)
                if allocation in occupancy[key]:
                    violations.append(f"Session {index}: {key} {resource} overlaps at {period_id}.")
                occupancy[key].add(allocation)

    for (batch_id, subject_id), expected in required.items():
        actual = scheduled[batch_id, subject_id]
        if actual != expected:
            violations.append(f"{batch_id} / {subject_id}: expected {expected} weekly sessions, found {actual}.")

    gaps = 0
    daily_loads = {}
    for batch in data.batches:
        daily_loads[batch.id] = {}
        for day in data.days:
            occupied = [
                index for index, period in enumerate(data.periods)
                if (batch.id, day.id, period.id) in occupancy["batch"]
            ]
            daily_loads[batch.id][day.id] = len(occupied)
            if occupied:
                gaps += occupied[-1] - occupied[0] + 1 - len(occupied)

    return {
        "valid": not violations,
        "violation_count": len(violations),
        "violations": violations,
        "weekly_sessions_met": sum(scheduled[pair] == count for pair, count in required.items()),
        "weekly_requirements": len(required),
        "required_sessions": sum(required.values()),
        "scheduled_sessions": len(sessions),
        "gap_periods": gaps,
        "daily_periods_by_batch": daily_loads,
    }
