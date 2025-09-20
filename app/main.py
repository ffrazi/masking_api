from fastapi import FastAPI, UploadFile, File
from fastapi.responses import StreamingResponse, FileResponse
import mimetypes, io, tempfile, os, zipfile, shutil

from .parsers import mask_pdf, mask_image, mask_excel

app = FastAPI(title="PII/PHI Masking Service")

# ---------- single file endpoint ----------
@app.post("/mask")
async def mask_file(file: UploadFile = File(...)):
    content = await file.read()
    mtype = file.content_type or mimetypes.guess_type(file.filename)[0]

    if mtype == "application/pdf":
        masked_bytes = mask_pdf(content)
        filename = "masked.txt"
        media_type = "text/plain"

    elif mtype and mtype.startswith("image/"):
        masked_bytes = mask_image(content)
        filename = "masked.txt"
        media_type = "text/plain"

    elif mtype in [
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "application/vnd.ms-excel"
    ]:
        masked_bytes = mask_excel(content)
        filename = "masked.xlsx"
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

    else:
        return {"error": f"Unsupported file type: {mtype}"}

    return StreamingResponse(io.BytesIO(masked_bytes),
                             media_type=media_type,
                             headers={"Content-Disposition": f"attachment; filename={filename}"})


# ---------- folder (ZIP) endpoint ----------
@app.post("/mask_folder")
async def mask_folder(file: UploadFile = File(...)):
    """
    Accept a ZIP file containing PDFs, images, Excels.
    Returns a ZIP of masked files.
    """
    # Save uploaded zip to temp dir
    temp_dir = tempfile.mkdtemp()
    zip_path = os.path.join(temp_dir, file.filename)
    with open(zip_path, "wb") as f:
        f.write(await file.read())

    extract_dir = os.path.join(temp_dir, "input")
    os.makedirs(extract_dir, exist_ok=True)
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_dir)

    output_dir = os.path.join(temp_dir, "masked")
    os.makedirs(output_dir, exist_ok=True)

    # Walk through all files in extracted folder
    for root, dirs, files in os.walk(extract_dir):
        for fname in files:
            src_path = os.path.join(root, fname)
            relpath = os.path.relpath(src_path, extract_dir)
            dest_path = os.path.join(output_dir, relpath)
            os.makedirs(os.path.dirname(dest_path), exist_ok=True)

            ext = fname.lower()
            with open(src_path, "rb") as f:
                data = f.read()

            if ext.endswith(".pdf"):
                out_bytes = mask_pdf(data)
                with open(dest_path.replace(".pdf", "_masked.txt"), "wb") as out_f:
                    out_f.write(out_bytes)

            elif ext.endswith((".png", ".jpg", ".jpeg")):
                out_bytes = mask_image(data)
                with open(dest_path.replace(ext, "_masked.txt"), "wb") as out_f:
                    out_f.write(out_bytes)

            elif ext.endswith((".xlsx", ".xls")):
                out_bytes = mask_excel(data)
                with open(dest_path, "wb") as out_f:
                    out_f.write(out_bytes)

            else:
                # copy unsupported files
                shutil.copy(src_path, dest_path)

    # Zip the masked folder
    masked_zip_path = os.path.join(temp_dir, "masked_files.zip")
    shutil.make_archive(masked_zip_path.replace(".zip",""), 'zip', output_dir)

    return FileResponse(masked_zip_path, filename="masked_files.zip")
