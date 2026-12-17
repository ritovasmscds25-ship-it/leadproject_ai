from pathlib import Path
import json
from sqlalchemy.schema import CreateTable
from sqlalchemy.dialects import postgresql
from qualification import Extraction
from workflow import meta

Path("prompts/schema.json").write_text(
    json.dumps(Extraction.model_json_schema(), indent=2), encoding="utf8"
)
Path("001_postgres.sql").write_text(
    ";\n".join(
        str(
            CreateTable(t, if_not_exists=True).compile(dialect=postgresql.dialect())
        ).strip()
        for t in meta.sorted_tables
    )
    + ";\n",
    encoding="utf8",
)
