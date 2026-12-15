"""Tests for the TravelGo Flask application."""

from __future__ import annotations

import os
import sys
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from config import Config
from services.aws_service import AWSService


@pytest.fixture
def client(tmp_path):
    """Create a test client backed by an isolated temporary local store."""
    store_file = tmp_path / "test_store.json"

    class TestConfig(Config):
        TESTING = True
        TRAVELGO_STORAGE = "local"
        LOCAL_STORE_PATH = str(store_file)
        SECRET_KEY = "test-secret"

    app = create_app(TestConfig)
    with app.test_client() as test_client:
        yield test_client


def _register_and_login(client, name="Alex Morgan", email="alex@example.com", password="password123"):
    return client.post(
        "/register",
        data={
            "name": name,
            "email": email,
            "password": password,
            "confirm_password": password,
        },
        follow_redirects=True,
    )


def test_home_and_search_pages(client):
    start = client.get("/", follow_redirects=True)
    assert start.status_code == 200
    assert b"Create your TravelGo account" in start.data
    assert b'id="theme-toggle"' in start.data

    home = client.get("/browse", follow_redirects=True)
    assert home.status_code == 200
    assert "₹".encode("utf-8") in home.data
    assert b'id="theme-toggle"' in home.data

    assert client.get("/search/buses?origin=Mumbai").status_code == 200
    assert client.get("/search/trains?origin=Mumbai").status_code == 200
    assert client.get("/search/flights?stops=Nonstop").status_code == 200

    # Hotel luxury vs budget filters
    lux_resp = client.get("/search/hotels?tier=luxury")
    assert lux_resp.status_code == 200
    assert b"The Taj Mahal Palace" in lux_resp.data
    assert b"UrbanNest Pod" not in lux_resp.data

    budget_resp = client.get("/search/hotels?tier=budget")
    assert budget_resp.status_code == 200
    assert b"UrbanNest Pod" in budget_resp.data
    assert b"The Taj Mahal Palace" not in budget_resp.data


def test_register_login_logout_and_protected_routes(client):
    # Unauthenticated user redirected from protected routes
    resp = client.get("/my-bookings")
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]

    # Register
    reg = _register_and_login(client)
    assert reg.status_code == 200
    assert b"Welcome to TravelGo, Alex Morgan!" in reg.data

    # Logout
    out = client.get("/logout", follow_redirects=True)
    assert out.status_code == 200
    assert b"safely logged out" in out.data

    # Wrong password rejected
    bad_login = client.post(
        "/login",
        data={"email": "alex@example.com", "password": "wrongpassword"},
        follow_redirects=True,
    )
    assert bad_login.status_code == 401
    assert b"Invalid email or password" in bad_login.data

    # Valid login
    good_login = client.post(
        "/login",
        data={"email": "alex@example.com", "password": "password123"},
        follow_redirects=True,
    )
    assert good_login.status_code == 200
    assert b"Welcome back, Alex Morgan!" in good_login.data


def test_bus_seat_selection_booking_summary_and_cancellation(client):
    _register_and_login(client)

    # View seat map
    seat_page = client.get("/book/bus/BUS-101?date=2026-12-20")
    assert seat_page.status_code == 200
    assert b"1B" in seat_page.data

    # Book seats 1B and 1D
    book_resp = client.post(
        "/book/bus/BUS-101?date=2026-12-20",
        data={
            "date": "2026-12-20",
            "selected_seats": "1B,1D",
            "passenger_name": "Alex Morgan",
            "contact_phone": "555-0100",
        },
        follow_redirects=True,
    )
    assert book_resp.status_code == 200
    assert b"Booking Summary" in book_resp.data
    assert b"1B, 1D" in book_resp.data

    # Attempting to book already-booked seat 1B on same date fails with 409
    conflict_resp = client.post(
        "/book/bus/BUS-101?date=2026-12-20",
        data={
            "date": "2026-12-20",
            "selected_seats": "1B",
            "passenger_name": "Alex Morgan",
        },
    )
    assert conflict_resp.status_code == 409

    # My Bookings lists the booking
    my_resp = client.get("/my-bookings")
    assert my_resp.status_code == 200
    assert b"Shivneri Travels" in my_resp.data
    assert b"Confirmed" in my_resp.data

    # Extract booking_id from store and cancel it
    aws_service = client.application.extensions["aws_service"]
    bookings = aws_service.get_user_bookings("alex@example.com")
    assert len(bookings) == 1
    booking_id = bookings[0]["booking_id"]

    cancel_resp = client.post(
        f"/booking/{booking_id}/cancel",
        data={"next": "my_bookings"},
        follow_redirects=True,
    )
    assert cancel_resp.status_code == 200
    assert b"Cancelled" in cancel_resp.data


def test_hotel_train_flight_booking(client):
    _register_and_login(client)

    # Book a luxury hotel
    hotel_resp = client.post(
        "/book/hotel/HTL-401",
        data={
            "passenger_name": "Alex Morgan",
            "contact_phone": "555-0123",
            "date": "2026-12-22",
            "check_out": "2026-12-24",
            "nights": "2",
            "quantity": "1",
            "selected_option": "Deluxe King Suite",
        },
        follow_redirects=True,
    )
    assert hotel_resp.status_code == 200
    assert b"The Taj Mahal Palace" in hotel_resp.data
    assert b"2 night(s)" in hotel_resp.data

    # Book a train
    train_resp = client.post(
        "/book/train/TRN-201",
        data={
            "passenger_name": "Alex Morgan",
            "date": "2026-12-25",
            "quantity": "2",
            "selected_option": "Business",
        },
        follow_redirects=True,
    )
    assert train_resp.status_code == 200
    assert b"Vande Bharat Express" in train_resp.data


def test_boto3_aws_service_integration():
    """Verify AWSService delegates to boto3 DynamoDB & SNS when configured."""
    mock_users_table = MagicMock()
    mock_bookings_table = MagicMock()
    mock_resource = MagicMock()
    mock_resource.Table.side_effect = [mock_users_table, mock_bookings_table]
    mock_sns = MagicMock()

    with patch("services.aws_service.boto3.resource", return_value=mock_resource), patch(
        "services.aws_service.boto3.client", return_value=mock_sns
    ):
        svc = AWSService(
            region_name="us-east-1",
            users_table_name="TravelGoUsers",
            bookings_table_name="TravelGoBookings",
            sns_topic_arn="arn:aws:sns:us-east-1:123456789012:TravelGoAlerts",
            storage_mode="aws",
        )
        svc.create_user("Sam", "sam@example.com", "hashed-pw")
        mock_users_table.put_item.assert_called_once()

        svc.create_booking(
            {
                "booking_id": "TG-TEST1234",
                "user_email": "sam@example.com",
                "category": "flight",
                "title": "SkyJet Airways",
                "total_price": 240.90,
                "status": "Confirmed",
            }
        )
        mock_bookings_table.put_item.assert_called_once()
        mock_sns.publish.assert_called_once()
