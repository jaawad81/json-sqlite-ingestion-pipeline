import sqlite3
from pathlib import Path
from typing import Any

from json_practice_01.config import DATABASE_PATH,DATABASE_DIR


def valid_db_connection(conn:sqlite3.Connection | None)->bool:
    if conn is None:
        return False
    try:
        conn.execute("select 1").fetchone()
        return True
    except sqlite3.Error:
        return False


def db_connection(filePath:Path=DATABASE_PATH)->sqlite3.Connection:
    # if not filePath.exists():
    #     raise FileNotFoundError("File does not exist")
    conn=sqlite3.connect(filePath,timeout=5)
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA foreign_keys = ON;")    
    return conn

# metadata_insertion - will return True if not exists before
def db_Insertion_Metadata(conn:sqlite3.Connection,metadataPayload:dict[str,Any])->bool:
    query="""
    INSERT INTO metadata (batch_id,organisation_code,dataset,schema_version,extraction_timestamp,total_records) 
    VALUES (:batch_id,:organisation_code,:dataset,:schema_version,:extraction_timestamp,:total_records) ON CONFLICT(batch_id) DO NOTHING RETURNING batch_id
    """
    batch_id=None
    if valid_db_connection(conn):
        with conn:
             batch_id=conn.execute(query,metadataPayload).fetchone()
    if not batch_id is None:
         print(batch_id)
         return True  #---> sucessfully executed query and inserted data
    return False  # ---> data is already in the database so nothing happened


def db_insertion_Appointment(conn:sqlite3.Connection,appointmentPayload:list[dict[str,Any]]):
     patients=[]
     appointment_details=[]
     clinical_information=[]
     audit=[]


     for appointment in appointmentPayload:
          patients.append(appointment["patient"]) 
          appointment_details.append(appointment["appointment_details"])
          clinical_information.append(appointment["clinical_information"])
          audit.append(appointment["audit"])    
    #  print(appointment_details)   
     if conn:
            conn.execute("BEGIN")
            try:
                conn.execute("SAVEPOINT batch_appointment")
                _db_insert_patient(conn,patients)
                _db_insert_appointment(conn,appointment_details)
                _db_insert_clinical_information(conn,clinical_information)
                _db__insert_audit(conn,audit)
                conn.execute("RELEASE batch_appointment")
                conn.execute("COMMIT")
            except sqlite3.Error:
                conn.execute("ROLLBACK TO batch_appointment")
                conn.execute("RELEASE batch_appointment")
                raise


     
def _db_insert_patient(conn:sqlite3.Connection,patientPayload:dict[str,Any]):
     query="""
            INSERT INTO patient (patient_id,date_of_birth,gender,postcode)
            VALUES (:patient_id,:date_of_birth,:gender,:postcode) ON CONFLICT (patient_id) DO NOTHING 
        """
     conn.executemany(query,patientPayload)
     
def _db_insert_appointment(conn:sqlite3.Connection,appointmnetPayload:list[dict[str,Any]]):
     query="""
            INSERT INTO appointment (appointment_id,patient_id,appointment_date,appointment_time,department,appointment_type,status,duration)
            VALUES (:appointment_id,:patient_id,:appointment_date,:appointment_time,:department,:appointment_type,:status,:duration)
            ON CONFLICT (appointment_id) DO UPDATE SET department=:department, status=:status,appointment_type=:appointment_type,duration=:duration
       """
     conn.executemany(query,appointmnetPayload)

def _db_insert_clinical_information(conn:sqlite3.Connection,cIPayload:list[dict[str,Any]]):
     query="""
        INSERT INTO clinical_information (appointment_id,referral_required,referral_date,priority) VALUES
         (:appointment_id,:referral_required,:referral_date,:priority) ON CONFLICT DO NOTHING
        """
     conn.executemany(query,cIPayload)

def _db__insert_audit(conn:sqlite3.Connection,auditPayload:list[dict[str,Any]]):
     query="""
        INSERT INTO audit (created_at,updated_at,version,appointment_id) VALUES
        (:created_at,:updated_at,:version,:appointment_id) ON CONFLICT(appointment_id) 
        DO UPDATE SET updated_at=:updated_at, version=audit.version+0.1
        """
     conn.executemany(query,auditPayload)


        



def create_table(conn:sqlite3.Connection):
            script=  """
    CREATE TABLE IF NOT EXISTS patient(
    patient_id TEXT,
    date_of_birth TEXT NOT NULL,
    gender TEXT  CHECK (gender IN ('male','female','not prefer to say','other')),
    postcode TEXT,
    PRIMARY KEY (patient_id) 
    );

    CREATE TABLE IF NOT EXISTS appointment(
    appointment_id TEXT,
    patient_id TEXT,
    appointment_date TEXT NOT NULL,
    appointment_time TEXT NOT NULL,
    department TEXT NOT NULL,
    appointment_type TEXT NOT NULL,
    duration INTEGER CHECK( duration > 0 ),
    PRIMARY KEY (appointment_id),
    FOREIGN KEY (patient_id) REFERENCES patient(patient_id)
    );

    CREATE TABLE IF NOT EXISTS clinical_information(
    appointment_id TEXT,
    referral_required INTEGER CHECK (referral_required IN (0,1)),
    referral_date TEXT,
    priority TEXT,
    PRIMARY KEY (appointment_id),
    FOREIGN KEY (appointment_id) REFERENCES appointment(appointment_id)
    );

    CREATE TABLE IF NOT EXISTS audit(
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    version INTEGER DEFAULT 1,
    appointment_id TEXT,
    PRIMARY KEY (appointment_id),
    FOREIGN KEY (appointment_id) REFERENCES appointment(appointment_id)
    );

"""
            cursor=conn.cursor()
            cursor.executescript(script)
            cursor.close()




