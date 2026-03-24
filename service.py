from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


async def get_weight_logs(request: Request, db: Session):

    query = db.query(models.WeightLogs)

    weight_logs_all = query.all()
    weight_logs_all = (
        [new_data.to_dict() for new_data in weight_logs_all]
        if weight_logs_all
        else weight_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weight_logs_all": weight_logs_all},
    }
    return res


async def get_weight_logs_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.WeightLogs)
    query = query.filter(and_(models.WeightLogs.id == id))

    weight_logs_one = query.first()

    weight_logs_one = (
        (
            weight_logs_one.to_dict()
            if hasattr(weight_logs_one, "to_dict")
            else vars(weight_logs_one)
        )
        if weight_logs_one
        else weight_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weight_logs_one": weight_logs_one},
    }
    return res


async def post_weight_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostWeightLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    weight_kg: float = raw_data.weight_kg
    entry_date_dt: str = convert_to_datetime(raw_data.entry_date_dt)

    record_to_be_added = {
        "user_id": user_id,
        "weight_kg": weight_kg,
        "entry_date_dt": entry_date_dt,
    }
    new_weight_logs = models.WeightLogs(**record_to_be_added)
    db.add(new_weight_logs)
    db.commit()
    # db.refresh(new_weight_logs)
    weight_logs_inserted_record = new_weight_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weight_logs_inserted_record": weight_logs_inserted_record},
    }
    return res


async def put_weight_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWeightLogsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    weight_kg: float = raw_data.weight_kg
    entry_date_dt: str = convert_to_datetime(raw_data.entry_date_dt)

    query = db.query(models.WeightLogs)
    query = query.filter(and_(models.WeightLogs.id == id))
    weight_logs_edited_record = query.first()

    if weight_logs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "weight_kg": weight_kg,
            "entry_date_dt": entry_date_dt,
        }.items():
            setattr(weight_logs_edited_record, key, value)

        db.commit()

        # db.refresh(weight_logs_edited_record)

        weight_logs_edited_record = (
            weight_logs_edited_record.to_dict()
            if hasattr(weight_logs_edited_record, "to_dict")
            else vars(weight_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weight_logs_edited_record": weight_logs_edited_record},
    }
    return res


async def delete_weight_logs_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.WeightLogs)
    query = query.filter(and_(models.WeightLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        weight_logs_deleted = record_to_delete.to_dict()
    else:
        weight_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weight_logs_deleted": weight_logs_deleted},
    }
    return res


async def get_profiles(request: Request, db: Session):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    target_calories: Union[int, float] = raw_data.target_calories
    activity_level: str = raw_data.activity_level
    goal_type: str = raw_data.goal_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "goal_type": goal_type,
        "created_at_dt": created_at_dt,
        "activity_level": activity_level,
        "target_calories": target_calories,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    # db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    target_calories: Union[int, float] = raw_data.target_calories
    activity_level: str = raw_data.activity_level
    goal_type: str = raw_data.goal_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "goal_type": goal_type,
            "created_at_dt": created_at_dt,
            "activity_level": activity_level,
            "target_calories": target_calories,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        # db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_meal_logs(request: Request, db: Session):

    query = db.query(models.MealLogs)

    meal_logs_all = query.all()
    meal_logs_all = (
        [new_data.to_dict() for new_data in meal_logs_all]
        if meal_logs_all
        else meal_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"meal_logs_all": meal_logs_all},
    }
    return res


async def get_meal_logs_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.MealLogs)
    query = query.filter(and_(models.MealLogs.id == id))

    meal_logs_one = query.first()

    meal_logs_one = (
        (
            meal_logs_one.to_dict()
            if hasattr(meal_logs_one, "to_dict")
            else vars(meal_logs_one)
        )
        if meal_logs_one
        else meal_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"meal_logs_one": meal_logs_one},
    }
    return res


async def post_meal_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostMealLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    food_id: Union[int, float] = raw_data.food_id
    servings: float = raw_data.servings
    meal_type: str = raw_data.meal_type
    logged_at_dt: str = convert_to_datetime(raw_data.logged_at_dt)

    record_to_be_added = {
        "food_id": food_id,
        "user_id": user_id,
        "servings": servings,
        "meal_type": meal_type,
        "logged_at_dt": logged_at_dt,
    }
    new_meal_logs = models.MealLogs(**record_to_be_added)
    db.add(new_meal_logs)
    db.commit()
    # db.refresh(new_meal_logs)
    meal_logs_inserted_record = new_meal_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"meal_logs_inserted_record": meal_logs_inserted_record},
    }
    return res


async def put_meal_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMealLogsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    food_id: Union[int, float] = raw_data.food_id
    servings: float = raw_data.servings
    meal_type: str = raw_data.meal_type
    logged_at_dt: str = convert_to_datetime(raw_data.logged_at_dt)

    query = db.query(models.MealLogs)
    query = query.filter(and_(models.MealLogs.id == id))
    meal_logs_edited_record = query.first()

    if meal_logs_edited_record:
        for key, value in {
            "id": id,
            "food_id": food_id,
            "user_id": user_id,
            "servings": servings,
            "meal_type": meal_type,
            "logged_at_dt": logged_at_dt,
        }.items():
            setattr(meal_logs_edited_record, key, value)

        db.commit()

        # db.refresh(meal_logs_edited_record)

        meal_logs_edited_record = (
            meal_logs_edited_record.to_dict()
            if hasattr(meal_logs_edited_record, "to_dict")
            else vars(meal_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"meal_logs_edited_record": meal_logs_edited_record},
    }
    return res


async def delete_meal_logs_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.MealLogs)
    query = query.filter(and_(models.MealLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        meal_logs_deleted = record_to_delete.to_dict()
    else:
        meal_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"meal_logs_deleted": meal_logs_deleted},
    }
    return res


async def get_foods(request: Request, db: Session):

    query = db.query(models.Foods)

    foods_all = query.all()
    foods_all = (
        [new_data.to_dict() for new_data in foods_all] if foods_all else foods_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"foods_all": foods_all},
    }
    return res


async def get_foods_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Foods)
    query = query.filter(and_(models.Foods.id == id))

    foods_one = query.first()

    foods_one = (
        (foods_one.to_dict() if hasattr(foods_one, "to_dict") else vars(foods_one))
        if foods_one
        else foods_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"foods_one": foods_one},
    }
    return res


async def post_foods(
    request: Request,
    db: Session,
    raw_data: schemas.PostFoods,
):
    name: str = raw_data.name
    calories_100g: float = raw_data.calories_100g
    protein_g: float = raw_data.protein_g
    carbs_g: float = raw_data.carbs_g
    fat_g: float = raw_data.fat_g

    record_to_be_added = {
        "name": name,
        "fat_g": fat_g,
        "carbs_g": carbs_g,
        "protein_g": protein_g,
        "calories_100g": calories_100g,
    }
    new_foods = models.Foods(**record_to_be_added)
    db.add(new_foods)
    db.commit()
    # db.refresh(new_foods)
    foods_inserted_record = new_foods.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"foods_inserted_record": foods_inserted_record},
    }
    return res


async def put_foods_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFoodsId,
):
    id: Union[int, float] = raw_data.id
    name: str = raw_data.name
    calories_100g: float = raw_data.calories_100g
    protein_g: float = raw_data.protein_g
    carbs_g: float = raw_data.carbs_g
    fat_g: float = raw_data.fat_g

    query = db.query(models.Foods)
    query = query.filter(and_(models.Foods.id == id))
    foods_edited_record = query.first()

    if foods_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "fat_g": fat_g,
            "carbs_g": carbs_g,
            "protein_g": protein_g,
            "calories_100g": calories_100g,
        }.items():
            setattr(foods_edited_record, key, value)

        db.commit()

        # db.refresh(foods_edited_record)

        foods_edited_record = (
            foods_edited_record.to_dict()
            if hasattr(foods_edited_record, "to_dict")
            else vars(foods_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"foods_edited_record": foods_edited_record},
    }
    return res


async def delete_foods_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Foods)
    query = query.filter(and_(models.Foods.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        foods_deleted = record_to_delete.to_dict()
    else:
        foods_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"foods_deleted": foods_deleted},
    }
    return res


async def get_users(request: Request, db: Session):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    # db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        # db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res
