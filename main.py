from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, field_validator
from typing import Optional

from data import students


class StudentRequest(BaseModel):
    code: str
    name: str
    email: str
    age: int

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("name không được rỗng")
        return v

    @field_validator("email")
    @classmethod
    def email_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("email không được rỗng")
        return v

    @field_validator("age")
    @classmethod
    def age_positive(cls, v):
        if v <= 0:
            raise ValueError("age phải lớn hơn 0")
        return v


app = FastAPI()


# ==================== Students ====================

@app.post("/students", tags=["Students"], status_code=status.HTTP_201_CREATED)
def create_student(student_request: StudentRequest):
    for student in students:
        if student["code"] == student_request.code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Mã học viên (code) đã tồn tại"
            )

    new_id = max([s["id"] for s in students], default=0) + 1
    new_student = {
        "id": new_id,
        "code": student_request.code,
        "name": student_request.name,
        "email": student_request.email,
        "age": student_request.age,
    }
    students.append(new_student)
    return {
        "status": "success",
        "message": "Thêm học viên thành công",
        "data": new_student
    }


@app.get("/students", tags=["Students"], status_code=status.HTTP_200_OK)
def get_students(
    keyword: Optional[str] = None,
    min_age: Optional[int] = None,
    max_age: Optional[int] = None,
):
    result = students

    if keyword:
        kw = keyword.lower()
        result = [
            s for s in result
            if kw in s["name"].lower()
            or kw in s["code"].lower()
            or kw in s["email"].lower()
        ]

    if min_age is not None:
        result = [s for s in result if s["age"] >= min_age]

    if max_age is not None:
        result = [s for s in result if s["age"] <= max_age]

    return {
        "status": "success",
        "message": "Lấy danh sách học viên thành công",
        "data": result
    }


@app.get("/students/{student_id}", tags=["Students"], status_code=status.HTTP_200_OK)
def get_student_by_id(student_id: int):
    for student in students:
        if student["id"] == student_id:
            return {
                "status": "success",
                "message": "Lấy chi tiết học viên thành công",
                "data": student
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found"
    )


@app.put("/students/{student_id}", tags=["Students"], status_code=status.HTTP_200_OK)
def update_student(student_id: int, student_request: StudentRequest):
    target_student = None
    for student in students:
        if student["id"] == student_id:
            target_student = student
            break

    if target_student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    for student in students:
        if student["code"] == student_request.code and student["id"] != student_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Mã học viên (code) đã tồn tại"
            )

    target_student["code"] = student_request.code
    target_student["name"] = student_request.name
    target_student["email"] = student_request.email
    target_student["age"] = student_request.age

    return {
        "status": "success",
        "message": "Cập nhật học viên thành công",
        "data": target_student
    }


@app.delete("/students/{student_id}", tags=["Students"], status_code=status.HTTP_200_OK)
def delete_student(student_id: int):
    for student in students:
        if student["id"] == student_id:
            students.remove(student)
            return {
                "status": "success",
                "message": "Xoá học viên thành công",
                "data": student
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found"
    )