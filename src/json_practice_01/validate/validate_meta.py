from pydantic import BaseModel, Field,field_validator,StringConstraints,ConfigDict,model_validator
from typing import Annotated,Any
from datetime import datetime,timezone

# metadata: {
#     "source_system": "Hospital_Management_System",
#     "organisation_code": "RHM001",
#     "dataset": "patient_appointments",
#     "schema_version": "1.2",
#     "extraction_timestamp": "2026-12-23T08:30:00Z",
#     "batch_id": "BATCH_20261223_001",
#     "total_records": 3
#   }

NON_EMPTY_STR=Annotated[str,StringConstraints(strip_whitespace=True)]


class MetaData(BaseModel):
    model_config=ConfigDict(
        str_strip_whitespace=True,
        extra='forbid',
        populate_by_name=True
    
    )
    source_system:NON_EMPTY_STR=Field(pattern=r"^(?i)HOSPITAL_MANAGEMENT_SYSTEM$")
    organisation_code:NON_EMPTY_STR=Field(pattern=r"^(?i)RHM(?:00[1-9]|0[1-9]\d|[1-9]\d{2})$",alias="organization_code")
    dataset:NON_EMPTY_STR=Field(pattern=r"^(?i)patients?_appointments?$")
    schema_version:NON_EMPTY_STR=Field(pattern=r"^\d\.\d\.?\d*?$")
    extraction_timestamp:datetime
    batch_id:NON_EMPTY_STR=Field(pattern=r"^(?i)BATCH\_\d{8}\_\d{3}?")
    total_records:int= Field(min=1)

    @field_validator("extraction_timestamp")
    @classmethod
    def validate_timestamp(cls,val:datetime)->datetime:
        if isinstance(val,datetime):
            dt=val
        elif isinstance(val,str):
            try:
                dt=datetime.fromisoformat(val)
            except ValueError as exc:
                raise ValueError(f"{val} is not valid iso format datetime")
            else:
                raise ValueError(f"{val} is not valid datetime")

        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)

    @field_validator('source_system','organisation_code','dataset','schema_version','batch_id')
    @classmethod
    def cleaned_field(cls,val:str)->str:
        cleaned=val.strip()
        if not cleaned:
            raise ValueError("string cannot be empty")
        return cleaned

    def to_metadata_row(self)->dict[str,Any]:
        return (
            {
            "source_system": self.source_system,
            "organisation_code":self.organisation_code,
            "dataset": self.dataset,
            "schema_version": self.schema_version,
            "extraction_timestamp":self.extraction_timestamp.isoformat(),
            "batch_id": self.batch_id,
            "total_records": self.total_records
            }
        )
