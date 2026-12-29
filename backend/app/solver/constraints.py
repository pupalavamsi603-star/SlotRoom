from collections import defaultdict

from ortools.sat.python import cp_model

from app.models import AcademicData, Session


def build_mandatory_model(data: AcademicData):
    model = cp_model.CpModel()
    subjects = {subject.id: subject for subject in data.subjects}
    availability = {
        teacher.id: None if teacher.availability is None else {
            (slot.day_id, slot.period_id) for slot in teacher.availability
        }
        for teacher in data.faculty
    }
    batches, faculty, rooms = (defaultdict(list) for _ in range(3))
    placements = []

    for requirement in data.requirements:
        subject = subjects[requirement.subject_id]
        choices = []
        eligible = [teacher for teacher in data.faculty if subject.id in teacher.subject_ids]
        suitable = [room for room in data.rooms if room.kind == subject.kind]
        for start in range(len(data.periods) - subject.duration + 1):
            window = data.periods[start:start + subject.duration]
            if any(left.end != right.start for left, right in zip(window, window[1:])):
                continue
            period_ids = [period.id for period in window]
            for day in data.days:
                times = [(day.id, period_id) for period_id in period_ids]
                for teacher in eligible:
                    allowed = availability[teacher.id]
                    if allowed is not None and any(time not in allowed for time in times):
                        continue
                    for room in suitable:
                        chosen = model.new_bool_var(f"placement_{len(placements)}")
                        session = Session(
                            batch_id=requirement.batch_id, subject_id=subject.id,
                            faculty_id=teacher.id, room_id=room.id, day_id=day.id,
                            period_ids=period_ids,
                        )
                        placements.append((chosen, session))
                        choices.append(chosen)
                        for day_id, period_id in times:
                            batches[session.batch_id, day_id, period_id].append(chosen)
                            faculty[teacher.id, day_id, period_id].append(chosen)
                            rooms[room.id, day_id, period_id].append(chosen)
        model.add(sum(choices) == requirement.sessions)

    for resource in (batches, faculty, rooms):
        for choices in resource.values():
            model.add_at_most_one(choices)
    return model, placements, batches
