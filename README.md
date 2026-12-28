# json-sqlite-ingestion-pipeline
A pipeline that takes data from a nested json, stream it through pydantic validation and separate invalid data and ingest this data in batches of a fixed limit in sqlite.
