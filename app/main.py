from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uuid
import asyncio

from app.services.base64_service import file_to_base64, base64_to_tempfile
from app.services.text_extractor import extract_resume_text
from app.services.llm_parser import parse_resume_with_llm
from app.utils.helpers import validate_file_extension

app = FastAPI()

results_store = {}

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def process_resume(resume_id: str, file_bytes: bytes, filename: str):
    try:
        validate_file_extension(filename)

        base64_data = file_to_base64(file_bytes)
        suffix = "." + filename.split(".")[-1]
        path = base64_to_tempfile(base64_data, suffix)

        text = extract_resume_text(path)

        if not text.strip():
            raise ValueError("No text extracted from resume")

        parsed = parse_resume_with_llm(text)

        results_store[resume_id] = {
            "status": "completed",
            "parsed_resume": parsed,
        }

    except Exception as e:
        results_store[resume_id] = {
            "status": "error",
            "error": str(e),
        }


@app.post("/upload-resume")
async def upload_resume(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None
):
    if not file.filename:
        raise HTTPException(400, "Invalid file")

    file_bytes = await file.read()

    if not file_bytes:
        raise HTTPException(400, "Empty file")

    resume_id = str(uuid.uuid4())

    results_store[resume_id] = {
        "status": "processing"
    }

    background_tasks.add_task(
        process_resume,
        resume_id,
        file_bytes,
        file.filename
    )

    return {"resume_id": resume_id}

@app.get("/get-result/{resume_id}")
async def get_result(resume_id: str):

    if resume_id not in results_store:
        raise HTTPException(status_code=404, detail="Invalid resume_id")

    timeout = 60
    waited = 0

    while waited < timeout:
        result = results_store.get(resume_id)

        if result["status"] == "completed":
            return result

        if result["status"] == "error":
            raise HTTPException(
                status_code=500,
                detail=result.get("error", "Resume parsing failed")
            )

        await asyncio.sleep(2)
        waited += 2

    raise HTTPException(status_code=408, detail="Processing timeout")