from pydantic import BaseModel,Field,ConfigDict
from typing import Any
from enum import StrEnum
from datetime import datetime,time,date

from .validate_patient import Patient
from .validate_appointment_details import AppointmentDetails
from .validate_audit import Audit
from .validate_clinical_information import ClinincalInformation

class Appointment(BaseModel):
    _ID_PATTERN=r"^(?i)APT\d{5}$"
    model_config=ConfigDict(
        str_strip_whitespace=True,
        extra='forbid',
        populate_by_name=False,
        str_to_lower=True
    )
    appointment_id:str=Field(pattern=_ID_PATTERN)
    patient:Patient
    appointment_details:AppointmentDetails
    clinical_information:ClinincalInformation
    audit:Audit

    def _scalar(self,value: Any) -> Any:
      if isinstance(value, StrEnum):
          return value.value
      if isinstance(value, (date, datetime, time)):
          return value.isoformat()
      if isinstance(value, bool):
          return int(value)  # True -> 1, False -> 0 (must stay before int check)
      return value
    
    def to_appointment_row(self)->dict[str,Any]:
      sections={
                "patient":self.patient.to_row_patient(),
                   "appointment_details":{
                      "appointment_id":self.appointment_id,
                      "patient_id":self.patient.patient_id,
                      **self.appointment_details.to_row_appointment_details()},
                   "clinical_information":{
                      "appointment_id":self.appointment_id,
                       **self.clinical_information.to_row_clinical_information()},
                   "audit":{
                      "appointment_id":self.appointment_id,
                      **self.audit.to_row_audit()}
      }
      
      return(
        {
          **{
             section:{k:self._scalar(v) for k,v in  data.items()}
             for section,data in sections.items()
          }

        }
      )



# appointments=[
#     {
#       "appointment_id": "APT10001",
#       "patient": {
#         "patient_id": "PAT1001",
#         "date_of_birth": "1985-04-12",
#         "gender": "Female",
#         "postcode": "PO1 1AA"
#       },
#       "appointment_details": {
#         "appointment_date": "2026-12-20",
#         "appointment_time": "09:30:00",
#         "department": "Cardiology",
#         "appointment_type": "Outpatient",
#         "status": "Completed",
#         "duration_minutes": 30
#       },
#       "clinical_information": {
#         "referral_required": true,
#         "referral_date": "2026-10-15",
#         "priority": "Routine"
#       },
#       "audit": {
#         "created_at": "2026-10-15T10:30:00Z",
#         "updated_at": "2026-12-20T10:00:00Z",
#         "record_version":1
#       }
#     }
# ]