import ast
import json
import os
from datetime import datetime, timezone
from typing import Any, Dict

import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pymongo import MongoClient
from pymongo.errors import PyMongoError

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", os.getenv("GROQ_API_URL", "https://api.groq.com/openai/v1"))
LLM_API_KEY = os.getenv("LLM_API_KEY", os.getenv("GROQ_API_KEY", ""))
LLM_MODEL = os.getenv("LLM_MODEL", os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"))

if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI is missing. Add it to backend/.env")

IN_MEMORY_MODE = False
IN_MEMORY_EMPLOYEES: list[dict[str, Any]] = []
IN_MEMORY_AUDIT_LOG: list[dict[str, Any]] = []
IN_MEMORY_TIMESHEETS: list[dict[str, Any]] = []

try:
    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=3000)
    client.server_info()
    db = client["ultimatix"]
    employees_collection = db["employees"]
    audit_collection = db["audit_log"]
    timesheet_collection = db["timesheets"]
except PyMongoError:
    IN_MEMORY_MODE = True
    client = None
    db = None
    employees_collection = None
    audit_collection = None
    timesheet_collection = None


def get_employee(emp_id: str) -> Dict[str, Any] | None:
    if IN_MEMORY_MODE:
        for employee in IN_MEMORY_EMPLOYEES:
            if employee.get("_id") == emp_id:
                return employee
        return None

    return employees_collection.find_one({"_id": emp_id})


def employee_count() -> int:
    if IN_MEMORY_MODE:
        return len(IN_MEMORY_EMPLOYEES)

    return employees_collection.count_documents({})


def seed_employee_record() -> None:
    employee = {
        "_id": "EMP001",
        "name": "Rahul Sharma",
        "project": "Project Apollo",
        "typical_hours": 8,
        "task_type": "Development",
        "last_week_notes": "Sprint 14 delivery",
    }

    if IN_MEMORY_MODE:
        if not IN_MEMORY_EMPLOYEES:
            IN_MEMORY_EMPLOYEES.append(employee)
        return

    if employees_collection.count_documents({}) == 0:
        employees_collection.insert_one(employee)


def insert_audit_record(record: Dict[str, Any]) -> None:
    if IN_MEMORY_MODE:
        IN_MEMORY_AUDIT_LOG.append(record)
        return

    audit_collection.insert_one(record)


def insert_timesheet_record(record: Dict[str, Any]) -> None:
    if IN_MEMORY_MODE:
        IN_MEMORY_TIMESHEETS.append(record)
        return

    timesheet_collection.insert_one(record)


def get_recent_audit_logs() -> list[dict[str, Any]]:
    if IN_MEMORY_MODE:
        return list(reversed(IN_MEMORY_AUDIT_LOG[-10:]))

    return list(audit_collection.find({}, {"_id": 0}).sort("timestamp", -1).limit(10))

app = FastAPI(title="Ultimatix Reimagined API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SmartFillRequest(BaseModel):
    module: str
    emp_id: str


class SubmitRequest(BaseModel):
    emp_id: str
    data: Dict[str, Any]


def extract_json(payload_text: str) -> Dict[str, Any]:
    text = payload_text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        candidate = text[start : end + 1]

        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            pass

        try:
            parsed = ast.literal_eval(candidate)
            if isinstance(parsed, dict):
                return parsed
        except (ValueError, SyntaxError):
            pass

    raise ValueError("Could not parse JSON from AI response")


@app.on_event("startup")
def seed_employee() -> None:
    seed_employee_record()


@app.post("/api/smart-fill")
def smart_fill(req: SmartFillRequest) -> Dict[str, Any]:
    employee = get_employee(req.emp_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    if not LLM_API_KEY:
        raise HTTPException(status_code=500, detail="LLM_API_KEY is missing in backend/.env")

    prompt = (
        "You are an HR assistant. Based on this employee profile:\n"
        f"Name: {employee['name']}, Project: {employee['project']}, Typical hours: {employee['typical_hours']}/day,\n"
        f"Task type: {employee['task_type']}\n"
        "Return ONLY a JSON object with no extra text:\n"
        "{\n"
        "  \"project\": \"...\",\n"
        "  \"hours_mon\": 8, \"hours_tue\": 8, \"hours_wed\": 8,\n"
        "  \"hours_thu\": 8, \"hours_fri\": 8,\n"
        "  \"task_type\": \"...\",\n"
        "  \"notes\": \"...\"\n"
        "}"
    )

    try:
        # Temporary switch to Groq. Keep the Ollama block below commented for easy rollback.
        response = requests.post(
            f"{LLM_BASE_URL.rstrip('/')}/chat/completions",
            headers={
                "Authorization": f"Bearer {LLM_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": LLM_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2,
            },
            timeout=60,
        )
        response.raise_for_status()
        groq_payload = response.json()
        message = (
            groq_payload.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
        )
        parsed = extract_json(message)

        # response = requests.post(
        #     f"{OLLAMA_URL}/api/generate",
        #     json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
        #     timeout=60,
        # )
        # response.raise_for_status()
        # ollama_payload = response.json()
        # parsed = extract_json(ollama_payload.get("response", ""))

        insert_audit_record(
            {
                "emp_id": req.emp_id,
                "module": req.module,
                "action": "smart_fill",
                "result": parsed,
                "status": "success",
                "timestamp": datetime.now(timezone.utc),
            }
        )

        return parsed
    except Exception as exc:  # noqa: BLE001 - minimal demo error handling
        insert_audit_record(
            {
                "emp_id": req.emp_id,
                "module": req.module,
                "action": "smart_fill",
                "result": {"error": str(exc)},
                "status": "failed",
                "timestamp": datetime.now(timezone.utc),
            }
        )
        raise HTTPException(status_code=500, detail=f"Smart fill failed: {exc}") from exc


@app.post("/api/submit")
def submit_timesheet(req: SubmitRequest) -> Dict[str, str]:
    ref = "TS-2026-001"
    insert_timesheet_record(
        {
            "emp_id": req.emp_id,
            "data": req.data,
            "ref": ref,
            "timestamp": datetime.now(timezone.utc),
        }
    )
    return {"status": "success", "ref": ref}


@app.get("/api/audit")
def get_audit_logs() -> Dict[str, Any]:
    rows = get_recent_audit_logs()

    for row in rows:
        timestamp = row.get("timestamp")
        if isinstance(timestamp, datetime):
            row["timestamp"] = timestamp.isoformat()

    return {"entries": rows, "mode": "in-memory" if IN_MEMORY_MODE else "mongo"}


@app.get("/api/status")
def status() -> Dict[str, Any]:
    """Returns runtime status including storage mode and record counts."""
    mode = "in-memory" if IN_MEMORY_MODE else "mongo"

    try:
        employees_count = len(IN_MEMORY_EMPLOYEES) if IN_MEMORY_MODE else employees_collection.count_documents({})
    except Exception:
        employees_count = None

    try:
        audit_count = len(IN_MEMORY_AUDIT_LOG) if IN_MEMORY_MODE else audit_collection.count_documents({})
    except Exception:
        audit_count = None

    try:
        timesheet_count = len(IN_MEMORY_TIMESHEETS) if IN_MEMORY_MODE else timesheet_collection.count_documents({})
    except Exception:
        timesheet_count = None

    return {
        "mode": mode,
        "employees_count": employees_count,
        "audit_count": audit_count,
        "timesheet_count": timesheet_count,
    }


@app.post("/api/migrate")
def migrate_to_mongo() -> Dict[str, Any]:
    """Migrate in-memory records to MongoDB and switch to Mongo mode."""
    global IN_MEMORY_MODE, client, db, employees_collection, audit_collection, timesheet_collection

    if not IN_MEMORY_MODE:
        return {"status": "already_using_mongo", "message": "Already connected to MongoDB"}

    try:
        new_client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
        new_client.server_info()
        new_db = new_client["ultimatix"]
        new_employees = new_db["employees"]
        new_audit = new_db["audit_log"]
        new_timesheets = new_db["timesheets"]

        migrated_timesheets = 0
        migrated_audit = 0

        if IN_MEMORY_TIMESHEETS:
            new_timesheets.insert_many(IN_MEMORY_TIMESHEETS)
            migrated_timesheets = len(IN_MEMORY_TIMESHEETS)
            IN_MEMORY_TIMESHEETS.clear()

        if IN_MEMORY_AUDIT_LOG:
            new_audit.insert_many(IN_MEMORY_AUDIT_LOG)
            migrated_audit = len(IN_MEMORY_AUDIT_LOG)
            IN_MEMORY_AUDIT_LOG.clear()

        if not IN_MEMORY_EMPLOYEES:
            new_employees.insert_one(
                {
                    "_id": "EMP001",
                    "name": "Rahul Sharma",
                    "project": "Project Apollo",
                    "typical_hours": 8,
                    "task_type": "Development",
                    "last_week_notes": "Sprint 14 delivery",
                }
            )

        client = new_client
        db = new_db
        employees_collection = new_employees
        audit_collection = new_audit
        timesheet_collection = new_timesheets
        IN_MEMORY_MODE = False

        return {
            "status": "success",
            "message": "Successfully migrated to MongoDB",
            "timesheets_migrated": migrated_timesheets,
            "audit_logs_migrated": migrated_audit,
        }
    except PyMongoError as e:
        return {
            "status": "failed",
            "error": str(e),
            "message": "Failed to connect to MongoDB. Check MONGODB_URI in .env.",
        }
