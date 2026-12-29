from collections import Counter

from ortools.sat.python import cp_model

from app.models import AcademicData
from app.solver.constraints import build_mandatory_model
from app.solver.validator import validate_timetable

SOLVE_LIMIT_SECONDS = 5


def add_preferences(model, data, batches):
    periods_per_batch = Counter()
    durations = {subject.id: subject.duration for subject in data.subjects}
    for requirement in data.requirements:
        periods_per_batch[requirement.batch_id] += requirement.sessions * durations[requirement.subject_id]

    gaps, deviations = [], []
    day_count = len(data.days)
    for batch in data.batches:
        for day in data.days:
            occupied = []
            for period in data.periods:
                variable = model.new_bool_var("occupied")
                model.add(variable == sum(batches[batch.id, day.id, period.id]))
                occupied.append(variable)
            for index in range(1, len(occupied) - 1):
                before = model.new_bool_var("has_earlier_class")
                after = model.new_bool_var("has_later_class")
                gap = model.new_bool_var("gap")
                model.add_max_equality(before, occupied[:index])
                model.add_max_equality(after, occupied[index + 1:])
                model.add(gap >= before + after - occupied[index] - 1)
                gaps.append(gap)

            total = periods_per_batch[batch.id]
            deviation = model.new_int_var(0, max(total, day_count * len(occupied)), "daily_deviation")
            model.add_abs_equality(deviation, day_count * sum(occupied) - total)
            deviations.append(deviation)
    model.minimize(2 * day_count * sum(gaps) + sum(deviations))


def generate_timetable(data: AcademicData, time_limit: float = SOLVE_LIMIT_SECONDS):
    model, placements, batches = build_mandatory_model(data)
    add_preferences(model, data, batches)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = min(time_limit, SOLVE_LIMIT_SECONDS)
    solver.parameters.num_search_workers = 4
    status = solver.solve(model)
    if status == cp_model.MODEL_INVALID:
        raise RuntimeError("The scheduling model failed its internal checks.")

    result = {"status": solver.status_name(status), "execution_time_seconds": solver.wall_time}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        sessions = [session for chosen, session in placements if solver.boolean_value(chosen)]
        report = validate_timetable(data, sessions)
        if not report["valid"]:
            raise RuntimeError("The proposed timetable failed independent validation.")
        return {**result, "sessions": [session.model_dump() for session in sessions], "validation": report}
    message = (
        "No timetable satisfies all mandatory constraints. Review room availability, faculty coverage, and weekly session requirements."
        if status == cp_model.INFEASIBLE else
        "The solver reached its time limit before finding a timetable. Try generating again."
    )
    return {**result, "sessions": [], "validation": None, "message": message}
