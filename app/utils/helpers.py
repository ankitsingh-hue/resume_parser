from fastapi import HTTPException

def validate_file_extension(filename):
    allowed = ["pdf", "docx", "txt"]

    if "." not in filename:
        raise HTTPException(400, "Invalid filename")

    ext = filename.split(".")[-1].lower()

    if ext not in allowed:
        raise HTTPException(400, "Unsupported file type")

    return ext