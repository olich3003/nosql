#!/usr/bin/env python3
from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from pymongo import MongoClient
from pymongo.errors import PyMongoError


MONGO_URI = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017")
DB_NAME = os.getenv("DB_NAME", "uni")


def prompt_int(msg: str) -> int:
    while True:
        s = input(msg).strip()
        try:
            return int(s)
        except ValueError:
            print("Введите целое число.")


def prompt_str(msg: str, allow_empty: bool = False) -> str:
    while True:
        s = input(msg).strip()
        if s or allow_empty:
            return s
        print("Пустая строка не подходит.")


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def ensure_indexes(db) -> None:
    try:
        db.students.create_index([("student_id", "hashed")], name="student_id_hashed")
        db.events.create_index([("student_id", "hashed")], name="student_id_hashed")
        db.enrollments.create_index([("student_id", "hashed")], name="student_id_hashed")

        db.enrollments.create_index([("student_id", 1), ("course_id", 1)], name="student_course_idx")
        db.events.create_index([("student_id", 1), ("ts", -1)], name="student_ts_idx")
    except PyMongoError as e:
        print(f"WARNING: indexes not created: {e}")


def add_student(db) -> None:
    student_id = prompt_int("student_id: ")
    name = prompt_str("name: ")
    faculty = prompt_str("faculty: ")
    year = prompt_int("year: ")

    doc = {
        "student_id": student_id,
        "name": name,
        "faculty": faculty,
        "year": year,
        "created_at": utc_now(),
    }

    try:
        res = db.students.update_one({"student_id": student_id}, {"$set": doc}, upsert=True)
        if res.upserted_id is not None:
            print(f"OK: inserted, _id={res.upserted_id}")
        else:
            print("OK: updated")
    except PyMongoError as e:
        print(f"ERROR: {e}")


def get_student(db) -> None:
    student_id = prompt_int("student_id: ")
    try:
        doc = db.students.find_one({"student_id": student_id}, {"_id": 0})
        print(doc if doc else "Не найдено.")
    except PyMongoError as e:
        print(f"ERROR: {e}")


def add_enrollment(db) -> None:
    student_id = prompt_int("student_id: ")
    course_id = prompt_str("course_id: ")
    semester = prompt_str("semester (можно пусто): ", allow_empty=True)
    grade_s = prompt_str("grade (можно пусто): ", allow_empty=True)

    grade: Optional[int] = None
    if grade_s:
        try:
            grade = int(grade_s)
        except ValueError:
            grade = None

    doc = {
        "student_id": student_id,
        "course_id": course_id,
        "semester": semester if semester else None,
        "grade": grade,
        "created_at": utc_now(),
    }

    try:
        res = db.enrollments.insert_one(doc)
        print(f"OK: enrollment inserted, _id={res.inserted_id}")
    except PyMongoError as e:
        print(f"ERROR: {e}")


def list_enrollments(db) -> None:
    student_id = prompt_int("student_id: ")
    try:
        cur = db.enrollments.find({"student_id": student_id}, {"_id": 0}).sort("created_at", -1).limit(50)
        items = list(cur)
        if not items:
            print("Нет записей.")
            return
        for x in items:
            print(x)
    except PyMongoError as e:
        print(f"ERROR: {e}")


def add_event(db) -> None:
    student_id = prompt_int("student_id: ")
    event = prompt_str("event: ")
    payload = prompt_str("payload (можно пусто): ", allow_empty=True)

    doc: Dict[str, Any] = {"student_id": student_id, "ts": utc_now(), "event": event}
    if payload:
        doc["payload"] = payload

    try:
        res = db.events.insert_one(doc)
        print(f"OK: event inserted, _id={res.inserted_id}")
    except PyMongoError as e:
        print(f"ERROR: {e}")


def list_last_events(db) -> None:
    student_id = prompt_int("student_id: ")
    limit_n = prompt_int("сколько последних событий? (1-100): ")
    limit_n = max(1, min(limit_n, 100))

    try:
        cur = db.events.find({"student_id": student_id}, {"_id": 0}).sort("ts", -1).limit(limit_n)
        items = list(cur)
        if not items:
            print("Нет событий.")
            return
        for x in items:
            print(x)
    except PyMongoError as e:
        print(f"ERROR: {e}")


def show_stats(db) -> None:
    try:
        print("students   :", db.students.count_documents({}))
        print("events     :", db.events.count_documents({}))
        print("enrollments:", db.enrollments.count_documents({}))
    except PyMongoError as e:
        print(f"ERROR: {e}")


def main() -> int:
    print("=== Uni DB Console App ===")
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
        client.admin.command("ping")
    except PyMongoError as e:
        print(f"Не удалось подключиться к MongoDB: {e}")
        return 1

    db = client[DB_NAME]
    ensure_indexes(db)

    actions = {
        "1": ("Добавить/обновить студента", add_student),
        "2": ("Найти студента по student_id", get_student),
        "3": ("Добавить enrollment", add_enrollment),
        "4": ("Показать enrollments студента", list_enrollments),
        "5": ("Добавить event", add_event),
        "6": ("Показать последние события", list_last_events),
        "7": ("Статистика", show_stats),
        "0": ("Выход", None),
    }

    while True:
        print("\n--- Меню ---")
        for k in ["1", "2", "3", "4", "5", "6", "7", "0"]:
            print(f"{k}) {actions[k][0]}")
        choice = input("Выберите пункт: ").strip()

        if choice == "0":
            print("Пока!")
            return 0

        item = actions.get(choice)
        if not item:
            print("Нет такого пункта.")
            continue

        func = item[1]
        if func:
            func(db)


if __name__ == "__main__":
    raise SystemExit(main())
