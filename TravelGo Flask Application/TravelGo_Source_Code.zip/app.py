"""TravelGo Flask web application."""

from __future__ import annotations

import uuid
from datetime import date, datetime, timezone
from functools import wraps
from typing import Any, Callable

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from config import Config
from data.catalog import (
    BUSES,
    FLIGHTS,
    HOTELS,
    TRAINS,
    generate_bus_seat_map,
    get_item_by_category_and_id,
    search_buses,
    search_flights,
    search_hotels,
    search_trains,
)
from services.aws_service import AWSService


def create_app(config_object: type[Config] | None = None) -> Flask:
    """Create and configure the TravelGo Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_object or Config)

    aws_service = AWSService(
        region_name=app.config["AWS_REGION"],
        users_table_name=app.config["DYNAMODB_USERS_TABLE"],
        bookings_table_name=app.config["DYNAMODB_BOOKINGS_TABLE"],
        sns_topic_arn=app.config["SNS_TOPIC_ARN"],
        storage_mode=app.config["TRAVELGO_STORAGE"],
        local_store_path=app.config["LOCAL_STORE_PATH"],
    )
    app.extensions["aws_service"] = aws_service

    # ------------------------------------------------------------------
    # Auth helpers & context processor
    # ------------------------------------------------------------------
    def login_required(view: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(view)
        def wrapped(*args: Any, **kwargs: Any) -> Any:
            if not session.get("user_email"):
                flash("Please log in to continue with your booking.", "warning")
                return redirect(url_for("login", next=request.full_path))
            return view(*args, **kwargs)

        return wrapped

    @app.context_processor
    def inject_user() -> dict[str, Any]:
        return {
            "current_user": {
                "email": session.get("user_email"),
                "name": session.get("user_name"),
            }
            if session.get("user_email")
            else None,
            "today_iso": date.today().isoformat(),
            "storage_backend": "Local JSON (Fallback)" if aws_service.use_local else "AWS DynamoDB (boto3)",
        }

    # ------------------------------------------------------------------
    # Home & Browse
    # ------------------------------------------------------------------
    @app.route("/")
    def index() -> Any:
        if not session.get("user_email") and not session.get("browse_guest"):
            return redirect(url_for("register"))
        return render_template(
            "index.html",
            featured_buses=BUSES[:2],
            featured_trains=TRAINS[:2],
            featured_flights=FLIGHTS[:2],
            featured_hotels=HOTELS[:3],
        )

    @app.route("/browse")
    def browse() -> Any:
        session["browse_guest"] = True
        return redirect(url_for("index"))

    # ------------------------------------------------------------------
    # Register, Login, Logout
    # ------------------------------------------------------------------
    @app.route("/register", methods=["GET", "POST"])
    def register() -> Any:
        if session.get("user_email"):
            return redirect(url_for("index"))

        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            confirm_password = request.form.get("confirm_password", "")

            if not name or not email or not password:
                flash("All fields are required.", "danger")
                return render_template("register.html", name=name, email=email), 400
            if len(password) < 6:
                flash("Password must be at least 6 characters long.", "danger")
                return render_template("register.html", name=name, email=email), 400
            if password != confirm_password:
                flash("Passwords do not match.", "danger")
                return render_template("register.html", name=name, email=email), 400

            password_hash = generate_password_hash(password)
            try:
                user = aws_service.create_user(name=name, email=email, password_hash=password_hash)
            except ValueError as exc:
                flash(str(exc), "danger")
                return render_template("register.html", name=name, email=email), 409

            session.clear()
            session.permanent = True
            session["user_email"] = user["email"]
            session["user_name"] = user["name"]
            flash(f"Welcome to TravelGo, {user['name']}! Your account is ready.", "success")
            return redirect(url_for("index"))

        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login() -> Any:
        if session.get("user_email"):
            return redirect(url_for("index"))

        next_url = request.args.get("next") or request.form.get("next") or ""
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")

            if not email or not password:
                flash("Email and password are required.", "danger")
                return render_template("login.html", email=email, next_url=next_url), 400

            user = aws_service.get_user_by_email(email)
            if not user or not check_password_hash(user["password_hash"], password):
                flash("Invalid email or password.", "danger")
                return render_template("login.html", email=email, next_url=next_url), 401

            session.clear()
            session.permanent = True
            session["user_email"] = user["email"]
            session["user_name"] = user["name"]
            flash(f"Welcome back, {user['name']}!", "success")

            if next_url and next_url.startswith("/"):
                return redirect(next_url)
            return redirect(url_for("index"))

        return render_template("login.html", next_url=next_url)

    @app.route("/logout", methods=["GET", "POST"])
    def logout() -> Any:
        session.clear()
        flash("You have been safely logged out.", "info")
        return redirect(url_for("index"))

    # ------------------------------------------------------------------
    # Search routes: Buses, Trains, Flights, Hotels
    # ------------------------------------------------------------------
    @app.route("/search/buses")
    def search_buses_view() -> str:
        origin = request.args.get("origin", "")
        destination = request.args.get("destination", "")
        travel_date = request.args.get("date", date.today().isoformat())
        bus_type = request.args.get("bus_type", "all")

        results = search_buses(origin=origin, destination=destination, bus_type=bus_type)
        return render_template(
            "search_buses.html",
            buses=results,
            origin=origin,
            destination=destination,
            travel_date=travel_date,
            bus_type=bus_type,
        )

    @app.route("/search/trains")
    def search_trains_view() -> str:
        origin = request.args.get("origin", "")
        destination = request.args.get("destination", "")
        travel_date = request.args.get("date", date.today().isoformat())
        travel_class = request.args.get("travel_class", "all")

        results = search_trains(origin=origin, destination=destination, travel_class=travel_class)
        return render_template(
            "search_trains.html",
            trains=results,
            origin=origin,
            destination=destination,
            travel_date=travel_date,
            travel_class=travel_class,
        )

    @app.route("/search/flights")
    def search_flights_view() -> str:
        origin = request.args.get("origin", "")
        destination = request.args.get("destination", "")
        travel_date = request.args.get("date", date.today().isoformat())
        cabin_class = request.args.get("cabin_class", "all")
        stops = request.args.get("stops", "all")

        results = search_flights(
            origin=origin,
            destination=destination,
            cabin_class=cabin_class,
            stops=stops,
        )
        return render_template(
            "search_flights.html",
            flights=results,
            origin=origin,
            destination=destination,
            travel_date=travel_date,
            cabin_class=cabin_class,
            stops=stops,
        )

    @app.route("/search/hotels")
    def search_hotels_view() -> str:
        city = request.args.get("city", "")
        check_in = request.args.get("check_in", date.today().isoformat())
        check_out = request.args.get("check_out", date.today().isoformat())
        tier = request.args.get("tier", "all").lower()
        max_price_raw = request.args.get("max_price", "").strip()
        min_stars_raw = request.args.get("min_stars", "").strip()

        max_price = float(max_price_raw) if max_price_raw else None
        min_stars = int(min_stars_raw) if min_stars_raw else None

        results = search_hotels(
            city=city,
            tier=tier,
            max_price=max_price,
            min_stars=min_stars,
        )
        return render_template(
            "search_hotels.html",
            hotels=results,
            city=city,
            check_in=check_in,
            check_out=check_out,
            tier=tier,
            max_price=max_price_raw,
            min_stars=min_stars_raw,
        )

    # ------------------------------------------------------------------
    # Dynamic Bus Seat Selection & Booking
    # ------------------------------------------------------------------
    @app.route("/book/bus/<item_id>", methods=["GET", "POST"])
    @login_required
    def book_bus(item_id: str) -> Any:
        bus = get_item_by_category_and_id("bus", item_id)
        if not bus:
            abort(404)

        travel_date = request.values.get("date", date.today().isoformat())
        booked_seats = aws_service.get_booked_seats_for_item(item_id, travel_date)
        seat_map = generate_bus_seat_map(bus, booked_seats=booked_seats)

        if request.method == "POST":
            selected_raw = request.form.get("selected_seats", "")
            selected_seats = [s.strip() for s in selected_raw.split(",") if s.strip()]
            passenger_name = request.form.get("passenger_name", session.get("user_name", "")).strip()
            contact_phone = request.form.get("contact_phone", "").strip()

            if not selected_seats:
                flash("Please select at least one seat from the seat map.", "danger")
                return render_template(
                    "seat_selection.html",
                    bus=bus,
                    seat_map=seat_map,
                    travel_date=travel_date,
                ), 400

            unavailable = set(bus.get("pre_booked_seats", [])) | booked_seats
            conflict = [s for s in selected_seats if s in unavailable]
            if conflict:
                flash(
                    f"Seat(s) {', '.join(conflict)} are already booked. Please choose other seats.",
                    "danger",
                )
                return render_template(
                    "seat_selection.html",
                    bus=bus,
                    seat_map=seat_map,
                    travel_date=travel_date,
                ), 409

            unit_price = float(bus["price"])
            subtotal = unit_price * len(selected_seats)
            taxes = round(subtotal * 0.08, 2)
            total_price = round(subtotal + taxes, 2)

            booking_id = f"TG-{uuid.uuid4().hex[:8].upper()}"
            booking = {
                "booking_id": booking_id,
                "user_email": session["user_email"],
                "passenger_name": passenger_name or session["user_name"],
                "contact_phone": contact_phone or "N/A",
                "category": "bus",
                "item_id": bus["id"],
                "title": f"{bus['operator']} ({bus['bus_type']})",
                "route_or_location": f"{bus['origin']} → {bus['destination']}",
                "travel_date": travel_date,
                "departure": bus["departure"],
                "arrival": bus["arrival"],
                "selected_seats": selected_seats,
                "quantity": len(selected_seats),
                "unit_price": unit_price,
                "taxes": taxes,
                "total_price": total_price,
                "status": "Confirmed",
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
            aws_service.create_booking(booking)
            flash(f"Bus booking {booking_id} confirmed!", "success")
            return redirect(url_for("booking_summary", booking_id=booking_id))

        return render_template(
            "seat_selection.html",
            bus=bus,
            seat_map=seat_map,
            travel_date=travel_date,
        )

    # ------------------------------------------------------------------
    # Train, Flight, and Hotel Booking
    # ------------------------------------------------------------------
    @app.route("/book/<category>/<item_id>", methods=["GET", "POST"])
    @login_required
    def book_item(category: str, item_id: str) -> Any:
        category = category.lower()
        if category not in {"train", "flight", "hotel"}:
            abort(404)

        item = get_item_by_category_and_id(category, item_id)
        if not item:
            abort(404)

        travel_date = request.values.get("date", date.today().isoformat())
        check_out = request.values.get("check_out", travel_date)

        if request.method == "POST":
            passenger_name = request.form.get("passenger_name", session.get("user_name", "")).strip()
            contact_phone = request.form.get("contact_phone", "").strip()

            if category in {"train", "flight"}:
                options = item["classes"]
                selected_option = request.form.get("selected_option", next(iter(options)))
                if selected_option not in options:
                    selected_option = next(iter(options))
                quantity = max(1, min(6, int(request.form.get("quantity", 1))))
                unit_price = float(options[selected_option])
                subtotal = unit_price * quantity
                title = (
                    f"{item['name']} ({item['train_number']})"
                    if category == "train"
                    else f"{item['airline']} ({item['flight_number']})"
                )
                route_or_location = f"{item['origin']} → {item['destination']}"
                extra = {
                    "travel_class": selected_option,
                    "departure": item["departure"],
                    "arrival": item["arrival"],
                }
            else:
                options = item["room_types"]
                selected_option = request.form.get("selected_option", next(iter(options)))
                if selected_option not in options:
                    selected_option = next(iter(options))
                nights = max(1, min(30, int(request.form.get("nights", 1))))
                rooms = max(1, min(5, int(request.form.get("quantity", 1))))
                quantity = nights * rooms
                unit_price = float(options[selected_option])
                subtotal = unit_price * quantity
                title = f"{item['name']} ({item['tier'].title()})"
                route_or_location = f"{item['city']} — {item['neighborhood']}"
                extra = {
                    "room_type": selected_option,
                    "hotel_tier": item["tier"].title(),
                    "nights": nights,
                    "rooms": rooms,
                    "check_out": check_out,
                }

            taxes = round(subtotal * 0.10, 2)
            total_price = round(subtotal + taxes, 2)
            booking_id = f"TG-{uuid.uuid4().hex[:8].upper()}"

            booking = {
                "booking_id": booking_id,
                "user_email": session["user_email"],
                "passenger_name": passenger_name or session["user_name"],
                "contact_phone": contact_phone or "N/A",
                "category": category,
                "item_id": item["id"],
                "title": title,
                "route_or_location": route_or_location,
                "travel_date": travel_date,
                "selected_option": selected_option,
                "quantity": quantity,
                "unit_price": unit_price,
                "taxes": taxes,
                "total_price": total_price,
                "status": "Confirmed",
                "created_at": datetime.now(timezone.utc).isoformat(),
                **extra,
            }
            aws_service.create_booking(booking)
            flash(f"Booking {booking_id} confirmed!", "success")
            return redirect(url_for("booking_summary", booking_id=booking_id))

        return render_template(
            "book_item.html",
            category=category,
            item=item,
            travel_date=travel_date,
            check_out=check_out,
        )

    # ------------------------------------------------------------------
    # Booking Summary, My Bookings & Cancellation
    # ------------------------------------------------------------------
    @app.route("/booking/<booking_id>")
    @login_required
    def booking_summary(booking_id: str) -> str:
        booking = aws_service.get_booking(booking_id)
        if not booking or booking.get("user_email") != session["user_email"]:
            abort(404)
        return render_template("booking_summary.html", booking=booking)

    @app.route("/my-bookings")
    @login_required
    def my_bookings() -> str:
        status_filter = request.args.get("status", "all").lower()
        category_filter = request.args.get("category", "all").lower()

        bookings = aws_service.get_user_bookings(session["user_email"])
        if status_filter != "all":
            bookings = [b for b in bookings if b.get("status", "").lower() == status_filter]
        if category_filter != "all":
            bookings = [b for b in bookings if b.get("category", "").lower() == category_filter]

        return render_template(
            "my_bookings.html",
            bookings=bookings,
            status_filter=status_filter,
            category_filter=category_filter,
        )

    @app.route("/booking/<booking_id>/cancel", methods=["POST"])
    @login_required
    def cancel_booking_view(booking_id: str) -> Any:
        updated = aws_service.cancel_booking(booking_id, session["user_email"])
        if not updated:
            flash("Booking not found or you do not have permission to cancel it.", "danger")
            return redirect(url_for("my_bookings"))

        flash(f"Booking {booking_id} has been cancelled.", "info")
        next_target = request.form.get("next", "my_bookings")
        if next_target == "summary":
            return redirect(url_for("booking_summary", booking_id=booking_id))
        return redirect(url_for("my_bookings"))

    return app


app = create_app()

if __name__ == "__main__":
    import os

    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(debug=debug, host=host, port=port)
