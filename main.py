from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import mysql.connector
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import os

app = FastAPI()

# Path to frontend folder
frontend_path = os.path.join(os.path.dirname(__file__), "frontend")

# Mount frontend static files under /frontend
app.mount("/frontend", StaticFiles(directory=frontend_path), name="frontend")

# Serve index.html at root
@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    with open(os.path.join(frontend_path, "index.html"), "r", encoding="utf-8") as f:
        return f.read()

# Allow frontend JS to call APIs
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Can restrict to ["http://localhost:8000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MySQL connection
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="P@ssword12",
        database="student_db"
    )

# Pydantic model
class Student(BaseModel):
    StudentID: int
    Name: str
    Age: int
    Course: str

# CRUD Endpoints

@app.get("/students", response_model=List[Student])
def get_students():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students")
    results = cursor.fetchall()
    conn.close()
    return results

@app.post("/students")
def add_student(student: Student):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO students (StudentID, Name, Age, Course) VALUES (%s, %s, %s, %s)",
            (student.StudentID, student.Name, student.Age, student.Course)
        )
        conn.commit()
    except mysql.connector.IntegrityError:
        raise HTTPException(status_code=400, detail="Student ID already exists")
    finally:
        conn.close()
    return {"message": "Student added successfully"}

@app.put("/students/{id}")
def update_student(id: int, student: Student):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE students SET Name=%s, Age=%s, Course=%s WHERE StudentID=%s",
        (student.Name, student.Age, student.Course, id)
    )
    conn.commit()
    conn.close()
    return {"message": "Student updated successfully"}

@app.delete("/students/{id}")
def delete_student(id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE StudentID=%s", (id,))
    conn.commit()
    conn.close()
    return {"message": "Student deleted successfully"}