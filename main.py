from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

conn = sqlite3.connect("db.sqlite", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    content TEXT,
    owner_id INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS shares (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    doc_id INTEGER,
    user_id INTEGER
)
""")

conn.commit()

class Doc(BaseModel):
    title: str
    content: str
    owner_id: int

@app.post("/documents")
def create_doc(doc: Doc):
    cursor.execute(
        "INSERT INTO documents (title, content, owner_id) VALUES (?, ?, ?)",
        (doc.title, doc.content, doc.owner_id)
    )
    conn.commit()
    return {"message": "created"}

@app.get("/documents")
def get_docs(user_id: int):
    my_docs = cursor.execute(
        "SELECT * FROM documents WHERE owner_id=?",
        (user_id,)
    ).fetchall()

    shared_docs = cursor.execute("""
        SELECT d.* FROM documents d
        JOIN shares s ON d.id = s.doc_id
        WHERE s.user_id=?
    """, (user_id,)).fetchall()

    return {"my_docs": my_docs, "shared_docs": shared_docs}

@app.get("/documents/{doc_id}")
def get_doc(doc_id: int):
    return cursor.execute(
        "SELECT * FROM documents WHERE id=?",
        (doc_id,)
    ).fetchone()

@app.put("/documents/{doc_id}")
def update_doc(doc_id: int, doc: Doc):
    cursor.execute(
        "UPDATE documents SET title=?, content=? WHERE id=?",
        (doc.title, doc.content, doc_id)
    )
    conn.commit()
    return {"message": "updated"}

@app.post("/documents/{doc_id}/share")
def share_doc(doc_id: int, user_id: int):
    cursor.execute(
        "INSERT INTO shares (doc_id, user_id) VALUES (?, ?)",
        (doc_id, user_id)
    )
    conn.commit()
    return {"message": "shared"}

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    content = await file.read()
    return {"content": content.decode("utf-8")}