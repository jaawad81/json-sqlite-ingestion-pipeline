from  json_practice_01.load import load_json
from json_practice_01.validate import Appointment
from json_practice_01.validate import FlagAppointment
from json_practice_01.validate import MetaData
from json_practice_01.database import db_connection,db_Insertion_Metadata,db_insertion_Appointment

from pydantic import ValidationError


appointments=[{
      "appointment_id": "AP10001",
      "patient": {
        "patient_id": "PAT1001",
        "date_of_birth": "1985-04-12",
        "gender": "Female",
        "postcode": "PO1 1AA"
      },
      "appointment_details": {
        "appointment_date": "2026-12-20",
        "appointment_time": "09:30:00",
        "department": "Cardiology",
        "appointment_type": "Outpatient",
        "status": "Completed",
        "duration_minutes": 30
      },
      "clinical_information": {
        "referral_required": True,
        "referral_date": "2026-10-15",
        "priority": "Routine"
      },
      "audit": {
        "created_at": "2026-10-15T10:30:00Z",
        "updated_at": "2026-12-20T10:00:00Z",
        "record_version":1
      }
    },
    {
      "appointment_id": "APT10001",
      "patient": {
        "patient_id": "PAT1001",
        "date_of_birth": "1985-04-12",
        "gender": "Female",
        "postcode": "PO1 1AA"
      },
      "appointment_details": {
        "appointment_date": "2026-12-20",
        "appointment_time": "09:30:00",
        "department": "Cardiology",
        "appointment_type": "Outpatient",
        "status": "Completed",
        "duration_minutes": 30
      },
      "clinical_information": {
        "referral_required": True,
        "referral_date": "2026-10-15",
        "priority": "Routine"
      },
      "audit": {
        "created_at": "2026-10-15T10:30:00Z",
        "updated_at": "2026-12-20T10:00:00Z",
        "record_version":1
      }
    },
    
    
    ]



def main() -> None:
    batch=[]
    invalid=[]
    valid_appointment={}
    conn=db_connection()
    appointment=load_json()
    for appt in appointment:
        fg=FlagAppointment.flag_appointment(appt)
        if not fg.flag:
            valid_appointment=fg.appointment.to_appointment_row()
            batch.append(valid_appointment)
            valid_appointment = {}
        elif fg.flag: invalid.append({"appointment":fg.raw_data["appointment_id"],"reason":fg.reason})
        if len(batch)==2:
          db_insertion_Appointment(conn,batch)  
          batch=[]

    print(invalid)
          
        # will  do for 1 million appointments 
        # all is done in this for loop
      


if __name__=='__main__':
    main()