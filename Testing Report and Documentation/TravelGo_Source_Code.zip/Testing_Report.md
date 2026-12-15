# TravelGo: Cloud-Based Travel Booking Platform — Testing Report & Documentation

## 1. Project Overview
**TravelGo** is a Flask-based web application for searching and booking buses, trains, flights, and hotels (with Indian cities and ₹ INR pricing), backed by **AWS DynamoDB** for persistent storage, **AWS SNS** for real-time email notifications, and deployed on **Amazon EC2** using an **IAM Role** (`TravelGoEC2Role`).

- **Live Deployed URL:** `http://54.252.139.195:5000`
- **AWS Region:** `ap-southeast-2` (Asia Pacific — Sydney)
- **EC2 Instance:** `TravelGo-Server` (`i-07092988080bcad7a`, `t3.micro`, Amazon Linux 2023)
- **IAM Role Attached:** `TravelGoEC2Role` (`AmazonDynamoDBFullAccess`, `AmazonSNSFullAccess`)
- **Security Group:** `sg-0a7acbe3b4518979f` (Inbound TCP `22` SSH, TCP `5000` Flask App)

---

## 2. System Architecture & Workflow

```mermaid
flowchart LR
    U["User Browser"] -->|HTTP :5000| EC2["EC2: TravelGo-Server (Flask + boto3)"]
    EC2 -->|IAM Role: TravelGoEC2Role| DDB[("DynamoDB (ap-southeast-2)
    TravelGousers & TravelGoBookings")]
    EC2 -->|IAM Role: TravelGoEC2Role| SNS["SNS Topic: TravelGoBookingAlerts"]
    SNS -->|Email Alert| E["Confirmed Subscribers (abhaykaashyap@gmail.com)"]
```

### End-to-End Workflow
1. **Authentication:** Users register (`/register`) or log in (`/login`). Passwords are hashed using `werkzeug.security.generate_password_hash` and stored in `TravelGousers` (partition key: `email`). Sessions are secured with `HttpOnly` and `SameSite=Lax` cookies.
2. **Search & Filtering:** Users search Buses (`/search/buses`), Trains (`/search/trains`), Flights (`/search/flights`), and Hotels (`/search/hotels` with **Luxury**, **Budget**, price, and star-rating filters).
3. **Seat Selection & Booking:** Bus bookings (`/book/bus/<item_id>`) render a dynamic 2+2 seat map that disables already-booked seats for the selected travel date and computes taxes (8%) and total fare in ₹. Train, flight, and hotel bookings (`/book/<category>/<item_id>`) compute class/room pricing and 10% taxes.
4. **Persistence & Real-Time Alerts:** Confirmed bookings are stored in `TravelGoBookings` (partition key: `booking_id`) via `boto3`, triggering an SNS confirmation email. Cancelling a booking (`POST /booking/<booking_id>/cancel`) updates `status` to `Cancelled` in DynamoDB and triggers an SNS cancellation email.

---

## 3. Automated Test Suite Results (`pytest`)
Executed `python3 -m pytest -v` on the EC2 instance (`~/travelgo`) — **5 / 5 tests passed (1.58s)**:

| Test Case | Scope Verified | Status |
|---|---|---|
| `test_home_and_search_pages` | Home (`₹` & `#theme-toggle`), Bus/Train/Flight search, Hotel Luxury vs. Budget filters | PASSED |
| `test_register_login_logout_and_protected_routes` | Redirects on `/my-bookings`, registration, password hashing, invalid login `401`, logout | PASSED |
| `test_bus_seat_selection_booking_summary_and_cancellation` | Seat map rendering, multi-seat booking, `409` seat conflict prevention, summary, cancellation | PASSED |
| `test_hotel_train_flight_booking` | Luxury hotel multi-night booking & train class booking | PASSED |
| `test_boto3_aws_service_integration` | `boto3` DynamoDB `put_item` & SNS `publish` integration | PASSED |

---

## 4. AWS Resource & Integration Verification

### A. DynamoDB Tables (`ap-southeast-2`)
- **`TravelGousers`** (Partition key: `email (S)`, Status: `Active`, On-demand) — Stores `email`, `name`, `password_hash`, `created_at`.
- **`TravelGoBookings`** (Partition key: `booking_id (S)`, Status: `Active`, On-demand) — Stores `booking_id`, `user_email`, `category`, `title`, `route_or_location`, `travel_date`, `selected_seats` / `selected_option`, `total_price`, `status`, `created_at`, `cancelled_at`.

### B. SNS Notifications (`ap-southeast-2`)
- **Topic:** `TravelGoBookingAlerts` (`arn:aws:sns:ap-southeast-2:060668531458:TravelGoBookingAlerts`, Standard)
- **Subscription:** `abhaykaashyap@gmail.com` (Protocol: `EMAIL`, Status: `Confirmed`)
- **Verified Events:** Booking confirmation (`TravelGo Booking Confirmed: TG-...`) and booking cancellation (`TravelGo Booking Cancelled: TG-...`).

### C. IAM Role & EC2 Deployment
- **Role:** `TravelGoEC2Role` attached to `i-07092988080bcad7a` (`54.252.139.195`).
- **Live Verification:** Footer displays `Storage Backend: AWS DynamoDB (boto3)` confirming credential-free IAM Role authentication.

---

## 5. Conclusion
All six milestones of the **TravelGo** cloud platform are complete. The Flask application is live on Amazon EC2, securely integrated with DynamoDB and SNS via `TravelGoEC2Role`, and verified with automated tests and end-to-end cloud checks.
