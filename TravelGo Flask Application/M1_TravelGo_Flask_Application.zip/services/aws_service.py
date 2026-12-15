
"""AWS integration layer using boto3 (DynamoDB & SNS) with local fallback."""

from __future__ import annotations

import json
import os
import threading
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

import boto3
from boto3.dynamodb.conditions import Attr, Key
from botocore.exceptions import BotoCoreError, ClientError, NoCredentialsError


def _to_dynamo(value: Any) -> Any:
    """Recursively convert floats to Decimal for DynamoDB compatibility."""
    if isinstance(value, float):
        return Decimal(str(value))
    if isinstance(value, dict):
        return {k: _to_dynamo(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_to_dynamo(v) for v in value]
    return value


def _from_dynamo(value: Any) -> Any:
    """Recursively convert Decimal back to int/float for templates and JSON."""
    if isinstance(value, Decimal):
        return int(value) if value % 1 == 0 else float(value)
    if isinstance(value, dict):
        return {k: _from_dynamo(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_from_dynamo(v) for v in value]
    return value


class AWSService:
    """Manages TravelGo users, bookings, and notifications via boto3."""

    def __init__(
        self,
        region_name: str = "us-east-1",
        users_table_name: str = "TravelGoUsers",
        bookings_table_name: str = "TravelGoBookings",
        sns_topic_arn: str = "",
        storage_mode: str = "auto",
        local_store_path: str = "data/local_store.json",
    ) -> None:
        self.region_name = region_name
        self.users_table_name = users_table_name
        self.bookings_table_name = bookings_table_name
        self.sns_topic_arn = sns_topic_arn
        self.sns_region = self._extract_region_from_arn(sns_topic_arn) or region_name
        self.storage_mode = storage_mode
        self.local_store_path = local_store_path
        self._lock = threading.Lock()

        self._dynamodb = None
        self._users_table = None
        self._bookings_table = None
        self._sns_client = None
        self.use_local = storage_mode == "local"
        self.last_aws_error: str | None = None

        if not self.use_local:
            self._init_aws_clients()

    def _init_aws_clients(self) -> None:
        """Initialize boto3 DynamoDB and SNS clients, falling back if configured as auto."""
        try:
            self._dynamodb = boto3.resource("dynamodb", region_name=self.region_name)
            self._users_table = self._dynamodb.Table(self.users_table_name)
            self._bookings_table = self._dynamodb.Table(self.bookings_table_name)
            # Probe table existence only in auto mode so we know whether to fall back
            if self.storage_mode == "auto":
                self._users_table.load()
                self._bookings_table.load()
            if self.sns_topic_arn:
                self._sns_client = boto3.client("sns", region_name=self.sns_region)
        except (NoCredentialsError, ClientError, BotoCoreError) as exc:
            self.last_aws_error = str(exc)
            print(f"[TravelGo AWS] DynamoDB init failed ({exc}); using local fallback.")
            if self.storage_mode == "aws":
                raise
            self.use_local = True

    @staticmethod
    def _extract_region_from_arn(arn: str) -> str | None:
        """Extract AWS region from an ARN (e.g. arn:aws:sns:ap-south-1:123:topic)."""
        parts = arn.split(":") if arn else []
        return parts[3] if len(parts) >= 4 and parts[3] else None

    # ------------------------------------------------------------------
    # Local JSON store helpers (used in 'local' or fallback 'auto' mode)
    # ------------------------------------------------------------------
    def _read_local(self) -> dict[str, Any]:
        if not os.path.exists(self.local_store_path):
            return {"users": {}, "bookings": {}}
        with open(self.local_store_path, "r", encoding="utf-8") as fh:
            return json.load(fh)

    def _write_local(self, data: dict[str, Any]) -> None:
        os.makedirs(os.path.dirname(os.path.abspath(self.local_store_path)), exist_ok=True)
        with open(self.local_store_path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)

    # ------------------------------------------------------------------
    # User operations
    # ------------------------------------------------------------------
    def get_user_by_email(self, email: str) -> dict[str, Any] | None:
        """Fetch a user record by normalized email address."""
        normalized = email.strip().lower()
        if self.use_local:
            with self._lock:
                return self._read_local()["users"].get(normalized)

        resp = self._users_table.get_item(Key={"email": normalized})
        item = resp.get("Item")
        return _from_dynamo(item) if item else None

    def create_user(self, name: str, email: str, password_hash: str) -> dict[str, Any]:
        """Persist a new user with a hashed password."""
        normalized = email.strip().lower()
        user = {
            "email": normalized,
            "name": name.strip(),
            "password_hash": password_hash,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        if self.use_local:
            with self._lock:
                store = self._read_local()
                if normalized in store["users"]:
                    raise ValueError("An account with this email already exists.")
                store["users"][normalized] = user
                self._write_local(store)
            return user

        try:
            self._users_table.put_item(
                Item=_to_dynamo(user),
                ConditionExpression="attribute_not_exists(email)",
            )
        except ClientError as exc:
            if exc.response.get("Error", {}).get("Code") == "ConditionalCheckFailedException":
                raise ValueError("An account with this email already exists.") from exc
            raise
        return user

    # ------------------------------------------------------------------
    # Booking operations
    # ------------------------------------------------------------------
    def create_booking(self, booking: dict[str, Any]) -> dict[str, Any]:
        """Store a confirmed booking record."""
        if self.use_local:
            with self._lock:
                store = self._read_local()
                store["bookings"][booking["booking_id"]] = booking
                self._write_local(store)
        else:
            self._bookings_table.put_item(Item=_to_dynamo(booking))

        self.publish_notification(
            subject=f"TravelGo Booking Confirmed: {booking['booking_id']}",
            message=(
                f"Booking {booking['booking_id']} confirmed for {booking['user_email']} "
                f"({booking['category'].title()}: {booking['title']}). "
                f"Total: ₹{booking['total_price']:.2f}"
            ),
        )
        return booking

    def get_booking(self, booking_id: str) -> dict[str, Any] | None:
        """Retrieve a single booking by ID."""
        if self.use_local:
            with self._lock:
                return self._read_local()["bookings"].get(booking_id)

        resp = self._bookings_table.get_item(Key={"booking_id": booking_id})
        item = resp.get("Item")
        return _from_dynamo(item) if item else None

    def get_user_bookings(self, user_email: str) -> list[dict[str, Any]]:
        """List all bookings belonging to a user, newest first."""
        normalized = user_email.strip().lower()
        if self.use_local:
            with self._lock:
                bookings = [
                    b
                    for b in self._read_local()["bookings"].values()
                    if b.get("user_email") == normalized
                ]
        else:
            resp = self._bookings_table.scan(
                FilterExpression=Attr("user_email").eq(normalized)
            )
            bookings = [_from_dynamo(item) for item in resp.get("Items", [])]

        bookings.sort(key=lambda b: b.get("created_at", ""), reverse=True)
        return bookings

    def get_booked_seats_for_item(self, item_id: str, travel_date: str) -> set[str]:
        """Return seat labels already confirmed for a bus on a given date."""
        if self.use_local:
            with self._lock:
                bookings = list(self._read_local()["bookings"].values())
        else:
            resp = self._bookings_table.scan(
                FilterExpression=Attr("item_id").eq(item_id)
                & Attr("travel_date").eq(travel_date)
                & Attr("status").eq("Confirmed")
            )
            bookings = [_from_dynamo(item) for item in resp.get("Items", [])]

        taken: set[str] = set()
        for b in bookings:
            if (
                b.get("item_id") == item_id
                and b.get("travel_date") == travel_date
                and b.get("status") == "Confirmed"
            ):
                taken.update(b.get("selected_seats", []))
        return taken

    def cancel_booking(self, booking_id: str, user_email: str) -> dict[str, Any] | None:
        """Mark a user's booking as Cancelled if it belongs to them."""
        normalized = user_email.strip().lower()
        cancelled_at = datetime.now(timezone.utc).isoformat()

        if self.use_local:
            with self._lock:
                store = self._read_local()
                booking = store["bookings"].get(booking_id)
                if not booking or booking.get("user_email") != normalized:
                    return None
                booking["status"] = "Cancelled"
                booking["cancelled_at"] = cancelled_at
                self._write_local(store)
                updated = booking
        else:
            existing = self.get_booking(booking_id)
            if not existing or existing.get("user_email") != normalized:
                return None
            resp = self._bookings_table.update_item(
                Key={"booking_id": booking_id},
                UpdateExpression="SET #s = :status, cancelled_at = :cat",
                ExpressionAttributeNames={"#s": "status"},
                ExpressionAttributeValues={
                    ":status": "Cancelled",
                    ":cat": cancelled_at,
                },
                ReturnValues="ALL_NEW",
            )
            updated = _from_dynamo(resp.get("Attributes", existing))

        self.publish_notification(
            subject=f"TravelGo Booking Cancelled: {booking_id}",
            message=f"Booking {booking_id} for {normalized} has been cancelled.",
        )
        return updated

    # ------------------------------------------------------------------
    # SNS notification helper
    # ------------------------------------------------------------------
    def publish_notification(self, subject: str, message: str) -> bool:
        """Send an AWS SNS notification when SNS_TOPIC_ARN is configured."""
        if not self.sns_topic_arn:
            return False
        try:
            client = self._sns_client or boto3.client("sns", region_name=self.sns_region)
            client.publish(TopicArn=self.sns_topic_arn, Subject=subject[:100], Message=message)
            return True
        except (NoCredentialsError, ClientError, BotoCoreError) as exc:
            self.last_aws_error = f"SNS error: {exc}"
            print(f"[TravelGo AWS] SNS publish failed: {exc}")
            return False
