from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Kind = Literal["theory", "lab"]


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Named(Record):
    id: Name
    name: Name


class Batch(Named):
    department_id: Name


class Subject(Named):
    kind: Kind
    duration: int = Field(ge=1)


class Period(Named):
    start: str = Field(pattern=r"^(?:[01][0-9]|2[0-3]):[0-5][0-9]$")
    end: str = Field(pattern=r"^(?:[01][0-9]|2[0-3]):[0-5][0-9]$")


class Time(Record):
    day_id: Name
    period_id: Name


class Faculty(Named):
    subject_ids: list[Name]
    availability: list[Time] | None = None


class Room(Named):
    kind: Kind


class Requirement(Record):
    batch_id: Name
    subject_id: Name
    sessions: int = Field(ge=1)


class AcademicData(Record):
    name: Name
    departments: list[Named] = Field(min_length=1)
    batches: list[Batch] = Field(min_length=1)
    subjects: list[Subject] = Field(min_length=1)
    faculty: list[Faculty]
    rooms: list[Room]
    days: list[Named] = Field(min_length=1)
    periods: list[Period] = Field(min_length=1)
    requirements: list[Requirement] = Field(min_length=1)

    @model_validator(mode="after")
    def check_references(self):
        collections = ("departments", "batches", "subjects", "faculty", "rooms", "days", "periods")
        ids = {}
        for key in collections:
            records = getattr(self, key)
            ids[key] = {record.id for record in records}
            if len(ids[key]) != len(records):
                raise ValueError(f"Duplicate ID in {key}")
        for batch in self.batches:
            if batch.department_id not in ids["departments"]:
                raise ValueError(f"Unknown department for batch {batch.id}")
        for index, period in enumerate(self.periods):
            if period.start >= period.end or (index and self.periods[index - 1].end > period.start):
                raise ValueError("Periods must have positive duration and be ordered without overlaps")
        pairs = set()
        for requirement in self.requirements:
            pair = (requirement.batch_id, requirement.subject_id)
            if pair[0] not in ids["batches"] or pair[1] not in ids["subjects"]:
                raise ValueError("A requirement references an unknown batch or subject")
            if pair in pairs:
                raise ValueError("Duplicate batch and subject requirement")
            pairs.add(pair)
        for teacher in self.faculty:
            if set(teacher.subject_ids) - ids["subjects"]:
                raise ValueError(f"Unknown subject for faculty {teacher.id}")
            for time in teacher.availability or []:
                if time.day_id not in ids["days"] or time.period_id not in ids["periods"]:
                    raise ValueError(f"Unknown availability slot for faculty {teacher.id}")
        return self


class Session(Record):
    batch_id: Name
    subject_id: Name
    faculty_id: Name
    room_id: Name
    day_id: Name
    period_ids: list[Name] = Field(min_length=1)
