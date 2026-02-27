import json
from jsonschema import validate

def write_json(obj, path: str):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)

def validate_against_schema(obj, schema_path: str):
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema = json.load(f)
    validate(instance=obj, schema=schema)
