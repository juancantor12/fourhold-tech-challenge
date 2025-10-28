"""Does."""

from fastapi import FastAPI, HTTPException, Depends, File, UploadFile, Body
from src.controller import Controller
from src.db import Database

db = Database()
controller = Controller()
app = FastAPI()


@app.get("/")
def home():
    """Does."""
    return {"status": 200}


@app.get("/create_tables/")
def create_tables():
    """Does."""
    if controller.create_tables():
        return {"message": "Tables created"}
    raise HTTPException(
        status_code=500, detail="There was a problem creating the tables."
    )


@app.post("/login/")
def login(data: dict):
    """Does."""
    token = controller.login(data)
    if token:
        return {"token": token}

    raise HTTPException(
        status_code=500, detail="There was a problem generating the token."
    )


@app.get("/list_documents/")
def list_documents(user_data=Depends(controller.verify_token)):
    """Does."""
    try:
        documents = controller.get_documents(user_data["idx"])
        return documents
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"There was a problem retrieving the documents. {e}"
        ) from e


@app.post("/view/")
def view(payload: dict = Body(...), user_data=Depends(controller.verify_token)):
    """Does."""
    if "document_id" not in payload:
        raise HTTPException(
            status_code=422, detail="payload requires a document_id field"
        )
    document = controller.get_file_content(payload["document_id"], user_data["idx"])
    if document:
        return {"document": document}

    raise HTTPException(
        status_code=500, detail="There was a problem retrieving the file contents."
    )


@app.post("/upload/")
def upload(  # pylint: disable=R0913,R0917
    payload: dict = Body(...),
    user_data=Depends(controller.verify_token),
):
    """Does."""
    if controller.upload_file(
        user_data,
        payload["file_name"],
        payload["file_content"],
        payload["users"],
        payload["expiration_date"],
        payload["view_limit"],
    ):
        return {"status": 200}

    raise HTTPException(
        status_code=500, detail="There was a problem uploading the file."
    )
