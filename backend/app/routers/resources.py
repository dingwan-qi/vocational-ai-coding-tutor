"""Demo learning-resource routes."""
from datetime import datetime

from fastapi import APIRouter, Query

from app.schemas.common import success

router = APIRouter(prefix="/api/resources", tags=["学习资源"])

DEMO_RESOURCES = [
    {
        "id": "res_loop_boundary",
        "courseId": "1",
        "courseName": "Python 程序设计基础",
        "title": "循环边界常见错误讲义",
        "description": "讲解 range 上界、包含 n 与不包含 n 的区别，适合配合演示题目复习。",
        "fileType": "pdf",
        "fileSize": 524288,
        "downloadUrl": "https://example.com/demo/loop-boundary.pdf",
        "createdAt": "2026-07-27T10:00:00",
    },
    {
        "id": "res_python_sum",
        "courseId": "1",
        "courseName": "Python 程序设计基础",
        "title": "1 到 n 求和参考代码",
        "description": "包含循环累加写法和边界条件说明。",
        "fileType": "py",
        "fileSize": 2048,
        "downloadUrl": "https://example.com/demo/sum-1-to-n.py",
        "createdAt": "2026-07-27T10:05:00",
    },
]


@router.get("")
def list_resources(
    page: int = Query(1, ge=1),
    pageSize: int = Query(10, ge=1, le=100),
    courseId: str = Query(""),
    keyword: str = Query(""),
):
    items = DEMO_RESOURCES
    if courseId:
        items = [item for item in items if item["courseId"] == str(courseId)]
    if keyword:
        items = [
            item
            for item in items
            if keyword.lower() in item["title"].lower()
            or keyword.lower() in item["description"].lower()
        ]

    total = len(items)
    start = (page - 1) * pageSize
    end = start + pageSize
    return success(
        data={
            "items": items[start:end],
            "total": total,
            "page": page,
            "pageSize": pageSize,
            "totalPages": (total + pageSize - 1) // pageSize if total else 0,
        }
    )
