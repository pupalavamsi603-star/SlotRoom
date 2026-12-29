from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from app.database import DATA_DIR, Database, default_database
from app.models import AcademicData
from app.solver.generation import generate_timetable


def load_sample():
    return AcademicData.model_validate_json((DATA_DIR / "sample_data.json").read_text(encoding="utf-8"))


def create_app(database: Database | None = None):
    database = database or default_database()

    @asynccontextmanager
    async def lifespan(_app):
        database.initialize()
        database.load(load_sample(), initialize_only=True)
        yield

    app = FastAPI(title="SlotRoom", lifespan=lifespan)

    @app.get("/api/workspace")
    def workspace():
        return database.workspace()

    @app.post("/api/dataset/sample")
    def select_sample():
        database.load(load_sample())
        return database.workspace()

    @app.put("/api/dataset")
    def set_dataset(data: AcademicData):
        database.load(data)
        return database.workspace()

    @app.post("/api/timetables/generate")
    def generate():
        current = database.workspace()
        data = AcademicData.model_validate(current["dataset"])
        try:
            result = generate_timetable(data)
        except RuntimeError as error:
            raise HTTPException(status_code=500, detail=str(error)) from error
        if result["validation"] is not None:
            result = database.save(current["dataset_id"], result)
        return {**result, "dataset_id": current["dataset_id"]}

    return app


app = create_app()
