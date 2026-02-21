import base64
import tempfile

def file_to_base64(file_bytes):
    return base64.b64encode(file_bytes).decode()

def base64_to_tempfile(base64_str, suffix):
    file_bytes = base64.b64decode(base64_str)

    temp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    temp.write(file_bytes)
    temp.close()

    return temp.name