import argparse
import os
from datetime import date
from pathlib import Path
from typing import Annotated, Literal

from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, TypeAdapter, model_validator

from app.services.access import connect

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Definition(BaseModel):
    model_config = ConfigDict(extra="forbid")
    requirement_key: Text
    revision: int = Field(gt=0)
    title: Text
    criterion: Text
    check_code: Literal["products", "batch_fields", "movement_evidence", "recipient_trace"]
    applicability: Literal["all", "serialized_only"]
    source: Text
    source_passage: Text | None = None
    source_version: Text | None = None
    effective_date: date | None = None
    phase: Text | None = None
    remediation: Text

    @model_validator(mode="after")
    def phase_needs_provenance(self):
        if self.phase and not (self.source_passage and self.source_version and self.effective_date):
            raise ValueError("A phase needs a verified passage, source version and effective date")
        return self


def load_catalogue(url, file):
    definitions = TypeAdapter(list[Definition]).validate_json(file.read_bytes())
    with connect(url) as conn:
        for definition in definitions:
            data = definition.model_dump()
            existing = conn.execute(
                """SELECT requirement_key, revision, title, criterion, check_code, applicability,
                          source, source_passage, source_version, effective_date, phase, remediation
                   FROM compliance_requirement WHERE requirement_key = %s AND revision = %s""",
                (definition.requirement_key, definition.revision),
            ).fetchone()
            if existing is not None:
                if existing != data:
                    raise ValueError(f"Change the revision for {definition.requirement_key}")
                continue
            fields = ", ".join(data)
            parameters = ", ".join(["%s"] * len(data))
            conn.execute(f"INSERT INTO compliance_requirement ({fields}) VALUES ({parameters})",
                         tuple(data.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Load versioned readiness definitions from a verified seed file.")
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    load_dotenv()
    load_catalogue(os.environ["DATABASE_URL"], args.file)
