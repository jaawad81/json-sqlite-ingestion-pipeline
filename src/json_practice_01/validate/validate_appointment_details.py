from pydantic import BaseModel,Field, field_validator,ConfigDict,model_validator
from enum import StrEnum
from typing import Annotated,Any
from datetime import datetime,date,time
from zoneinfo import ZoneInfo


# "appointment_details": {
#         "appointment_date": "2026-12-20",
#         "appointment_time": "09:30:00",
#         "department": "Cardiology",
#         "appointment_type": "Outpatient",
#         "status": "Completed",
#         "duration_minutes": 30
#       }
LONDON_TZ=ZoneInfo('Europe/London')

class Status(StrEnum):
    CANCELLED="cancelled"
    SCHEDULED="schedulled"  #Scheduled
    COMPLETED="completed"
    UNATTENDED="unattended"

class Department(StrEnum):
    CARDIOLOGY = "cardiology" 
    NEUROLOGY = "neurology"
    ORTHOPAEDICS = "orthopaedics"

class AppointmentType(StrEnum):
    OUTPATIENT = "outpatient"
    FOLLOW_UP = "follow-up"


class AppointmentDetails(BaseModel):
    model_config=ConfigDict(
        str_strip_whitespace=True,
        str_to_lower=True,
        extra='forbid',
        populate_by_name=True
    )
    appointment_date:date
    appointment_time:time
    department:Department
    appointment_type:AppointmentType
    status:Status
    duration_minutes:Annotated[int,Field(gt=0,le=120)]

    @field_validator("department", "appointment_type", "status", mode="before")
    @classmethod
    def validate_str(cls, value: Any) -> Any:
        if isinstance(value, str):
            cleaned = value.strip().lower()
            if not cleaned:
                raise ValueError("Value must not be empty or whitespace.")
            return cleaned
        return value
        
    @field_validator("appointment_date",mode="before")
    @classmethod
    def validate_date(cls,value:Any)->date:
        if isinstance(value, datetime):
             raise ValueError(f"{value!r} must be a date, not a datetime")
        elif isinstance(value,date):
            return value
        elif isinstance(value,str):
            try:
                return date.fromisoformat(value.strip())
            except ValueError as exc:
                raise ValueError(f"{value!r} is not valid iso format date") from exc
        else:
            raise ValueError(f"{value} is not a valid date")

    @field_validator("appointment_time",mode="before")
    @classmethod
    def validate_time(cls,value:Any)->time:
        if isinstance(value, datetime):
            raise ValueError(f"{value!r} must be a time, not a datetime")
        if isinstance(value, time):
            return value
        if isinstance(value, str):
            try:
                return time.fromisoformat(value.strip())
            except ValueError as exc:
                raise ValueError(f"{value!r} is not a valid ISO format time") from exc
        raise ValueError(f"{value!r} is not a valid time")
    
    @model_validator(mode="after")
    def validate_status(self)->AppointmentDetails:
        now = datetime.now(LONDON_TZ)
        appointment_dt=datetime.combine(
            self.appointment_date,
            self.appointment_time,
            tzinfo=LONDON_TZ
        )
        if now>appointment_dt:
            if not self.status in [Status.CANCELLED,Status.UNATTENDED,Status.COMPLETED]:
                self.status=Status.UNATTENDED
                raise ValueError(f"{self.status} is invalid for a past appointment; "
                "expected Completed, Cancelled, or Unattended.")
        else:
            if not self.status  in [Status.SCHEDULED,Status.CANCELLED]:
                raise ValueError(
                    f"{self.status} is invalid for an upcoming appointment; "
                "expected Scheduled or Cancelled."
                )
        return self
    def to_row_appointment_details(self)->dict[str,Any]:
        return {
        "appointment_date":self.appointment_date,
        "appointment_time": self.appointment_time,
        "department": self.department,
        "appointment_type":self.appointment_type,
        "status": self.status,
        "duration": self.duration_minutes
        }







            


            # status of appontment validation as per time and date
            # if date is in future then it is either schedulled or cancelled nothing else 
            # if date is in past  then it is wither cancelled or unattended or completed
            # if date is today then check time 
            # if time has passed the it must be cancelled or unattended or completed
            # if time is in future then it must be cancelled, scheduleed


           