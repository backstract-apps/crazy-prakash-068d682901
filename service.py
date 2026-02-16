from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException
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
    from fastapi import HTTPException

    # ISO format with timezone handling
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            pass
    # supported datetime formats
    formats_to_try = [
        "%Y-%m-%dT%H:%M:%S.%f",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S.%f",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
        "%d-%m-%YT%H:%M:%S",
        "%d-%m-%Y %H:%M:%S",
        "%d-%m-%Y",
    ]
    for fmt in formats_to_try:
        try:
            return datetime.strptime(date_string, fmt)
        except ValueError:
            continue

    raise HTTPException(
        status_code=422,
        detail=f"Improper format in datetime: {date_string}. Expected formats: ISO 8601, YYYY-MM-DD [HH:MM:SS[.ffffff]], or DD-MM-YYYY [HH:MM:SS]",
    )


async def post_rent_payments(
    request: Request,
    db: Session,
    raw_data: schemas.PostRentPayments,
):
    tenant_id: Union[int, float] = raw_data.tenant_id
    amount: str = raw_data.amount
    payment_date: str = convert_to_datetime(raw_data.payment_date)
    payment_status: str = raw_data.payment_status

    record_to_be_added = {
        "amount": amount,
        "tenant_id": tenant_id,
        "payment_date": payment_date,
        "payment_status": payment_status,
    }
    new_rent_payments = models.RentPayments(**record_to_be_added)
    db.add(new_rent_payments)
    db.commit()
    db.refresh(new_rent_payments)
    rent_payments_inserted_record = new_rent_payments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rent_payments_inserted_record": rent_payments_inserted_record},
    }
    return res


async def delete_rent_payments_payment_id(
    request: Request, db: Session, payment_id: Union[int, float]
):

    query = db.query(models.RentPayments)
    query = query.filter(and_(models.RentPayments.payment_id == payment_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        rent_payments_deleted = record_to_delete.to_dict()
    else:
        rent_payments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rent_payments_deleted": rent_payments_deleted},
    }
    return res


async def get_tenants(request: Request, db: Session):

    query = db.query(models.Tenants)

    tenants_all = query.all()
    tenants_all = (
        [new_data.to_dict() for new_data in tenants_all] if tenants_all else tenants_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tenants_all": tenants_all},
    }
    return res


async def put_rent_payments_payment_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRentPaymentsPaymentId,
):
    payment_id: Union[int, float] = raw_data.payment_id
    tenant_id: Union[int, float] = raw_data.tenant_id
    amount: str = raw_data.amount
    payment_date: str = convert_to_datetime(raw_data.payment_date)
    payment_status: str = raw_data.payment_status

    query = db.query(models.RentPayments)
    query = query.filter(and_(models.RentPayments.payment_id == payment_id))
    rent_payments_edited_record = query.first()

    if rent_payments_edited_record:
        for key, value in {
            "amount": amount,
            "tenant_id": tenant_id,
            "payment_id": payment_id,
            "payment_date": payment_date,
            "payment_status": payment_status,
        }.items():
            setattr(rent_payments_edited_record, key, value)

        db.commit()

        db.refresh(rent_payments_edited_record)

        rent_payments_edited_record = (
            rent_payments_edited_record.to_dict()
            if hasattr(rent_payments_edited_record, "to_dict")
            else vars(rent_payments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rent_payments_edited_record": rent_payments_edited_record},
    }
    return res


async def get_rooms(request: Request, db: Session):

    query = db.query(models.Rooms)

    rooms_all = query.all()
    rooms_all = (
        [new_data.to_dict() for new_data in rooms_all] if rooms_all else rooms_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rooms_all": rooms_all},
    }
    return res


async def get_rent_payments(request: Request, db: Session):

    query = db.query(models.RentPayments)

    rent_payments_all = query.all()
    rent_payments_all = (
        [new_data.to_dict() for new_data in rent_payments_all]
        if rent_payments_all
        else rent_payments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rent_payments_all": rent_payments_all},
    }
    return res


async def delete_tenants_tenant_id(
    request: Request, db: Session, tenant_id: Union[int, float]
):

    query = db.query(models.Tenants)
    query = query.filter(and_(models.Tenants.tenant_id == tenant_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tenants_deleted = record_to_delete.to_dict()
    else:
        tenants_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tenants_deleted": tenants_deleted},
    }
    return res


async def get_tenants_tenant_id(
    request: Request, db: Session, tenant_id: Union[int, float]
):

    query = db.query(models.Tenants)
    query = query.filter(and_(models.Tenants.tenant_id == tenant_id))

    tenants_one = query.first()

    tenants_one = (
        (
            tenants_one.to_dict()
            if hasattr(tenants_one, "to_dict")
            else vars(tenants_one)
        )
        if tenants_one
        else tenants_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tenants_one": tenants_one},
    }
    return res


async def get_rent_payments_payment_id(
    request: Request, db: Session, payment_id: Union[int, float]
):

    query = db.query(models.RentPayments)
    query = query.filter(and_(models.RentPayments.payment_id == payment_id))

    rent_payments_one = query.first()

    rent_payments_one = (
        (
            rent_payments_one.to_dict()
            if hasattr(rent_payments_one, "to_dict")
            else vars(rent_payments_one)
        )
        if rent_payments_one
        else rent_payments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rent_payments_one": rent_payments_one},
    }
    return res


async def get_rooms_room_id(request: Request, db: Session, room_id: Union[int, float]):

    query = db.query(models.Rooms)
    query = query.filter(and_(models.Rooms.room_id == room_id))

    rooms_one = query.first()

    rooms_one = (
        (rooms_one.to_dict() if hasattr(rooms_one, "to_dict") else vars(rooms_one))
        if rooms_one
        else rooms_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rooms_one": rooms_one},
    }
    return res


async def post_tenants(
    request: Request,
    db: Session,
    raw_data: schemas.PostTenants,
):
    name: str = raw_data.name
    phone: str = raw_data.phone
    address: str = raw_data.address
    room_id: Union[int, float] = raw_data.room_id
    join_date: str = convert_to_datetime(raw_data.join_date)

    record_to_be_added = {
        "name": name,
        "phone": phone,
        "address": address,
        "room_id": room_id,
        "join_date": join_date,
    }
    new_tenants = models.Tenants(**record_to_be_added)
    db.add(new_tenants)
    db.commit()
    db.refresh(new_tenants)
    tenants_inserted_record = new_tenants.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tenants_inserted_record": tenants_inserted_record},
    }
    return res


async def post_rooms(
    request: Request,
    db: Session,
    raw_data: schemas.PostRooms,
):
    room_number: str = raw_data.room_number
    room_type: str = raw_data.room_type
    rent_amount: str = raw_data.rent_amount
    status: str = raw_data.status

    record_to_be_added = {
        "status": status,
        "room_type": room_type,
        "rent_amount": rent_amount,
        "room_number": room_number,
    }
    new_rooms = models.Rooms(**record_to_be_added)
    db.add(new_rooms)
    db.commit()
    db.refresh(new_rooms)
    rooms_inserted_record = new_rooms.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rooms_inserted_record": rooms_inserted_record},
    }
    return res


async def put_tenants_tenant_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTenantsTenantId,
):
    tenant_id: Union[int, float] = raw_data.tenant_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    address: str = raw_data.address
    room_id: Union[int, float] = raw_data.room_id
    join_date: str = convert_to_datetime(raw_data.join_date)

    query = db.query(models.Tenants)
    query = query.filter(and_(models.Tenants.tenant_id == tenant_id))
    tenants_edited_record = query.first()

    if tenants_edited_record:
        for key, value in {
            "name": name,
            "phone": phone,
            "address": address,
            "room_id": room_id,
            "join_date": join_date,
            "tenant_id": tenant_id,
        }.items():
            setattr(tenants_edited_record, key, value)

        db.commit()

        db.refresh(tenants_edited_record)

        tenants_edited_record = (
            tenants_edited_record.to_dict()
            if hasattr(tenants_edited_record, "to_dict")
            else vars(tenants_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tenants_edited_record": tenants_edited_record},
    }
    return res


async def put_rooms_room_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRoomsRoomId,
):
    room_id: Union[int, float] = raw_data.room_id
    room_number: str = raw_data.room_number
    room_type: str = raw_data.room_type
    rent_amount: str = raw_data.rent_amount
    status: str = raw_data.status

    query = db.query(models.Rooms)
    query = query.filter(and_(models.Rooms.room_id == room_id))
    rooms_edited_record = query.first()

    if rooms_edited_record:
        for key, value in {
            "status": status,
            "room_id": room_id,
            "room_type": room_type,
            "rent_amount": rent_amount,
            "room_number": room_number,
        }.items():
            setattr(rooms_edited_record, key, value)

        db.commit()

        db.refresh(rooms_edited_record)

        rooms_edited_record = (
            rooms_edited_record.to_dict()
            if hasattr(rooms_edited_record, "to_dict")
            else vars(rooms_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rooms_edited_record": rooms_edited_record},
    }
    return res


async def delete_rooms_room_id(
    request: Request, db: Session, room_id: Union[int, float]
):

    query = db.query(models.Rooms)
    query = query.filter(and_(models.Rooms.room_id == room_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        rooms_deleted = record_to_delete.to_dict()
    else:
        rooms_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rooms_deleted": rooms_deleted},
    }
    return res
