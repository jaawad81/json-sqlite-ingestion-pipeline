from pathlib import Path

CURRENT_DIR=Path(__file__).resolve().parent.parent
DATA_FILE_PATH= CURRENT_DIR /"data"/ "data.json"
DATABASE_DIR= CURRENT_DIR /"database"/ "file"
DATABASE_PATH= CURRENT_DIR /"database"/ "files"/ "database.db"
LOG_FILE_PATH=CURRENT_DIR /"log"/ "info.log"