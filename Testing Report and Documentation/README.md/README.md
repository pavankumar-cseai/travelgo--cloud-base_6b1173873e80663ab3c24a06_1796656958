# TravelGo — Team Leader Handoff Package

Everything needed for **SkillWallet Milestones 1–6** is included in this folder.

## 1. Live Deployed Application (Deliverable #5)
- **Live URL:** http://54.252.139.195:5000
- **Storage Backend:** `AWS DynamoDB (boto3)` (verified in page footer)
- **Theme:** Pure Black & White Minimalistic UI with Light/Dark mode toggle and ₹ (INR) pricing across Indian cities

## 2. AWS Infrastructure Details (Deliverables #2, #3, #4)
- **AWS Region:** `ap-southeast-2` (Asia Pacific — Sydney; `ap-south-1` is blocked by an AWS Organizations SCP on this account)
- **DynamoDB Tables (`ap-southeast-2`):**
  - `TravelGousers` — Partition key: `email (S)` | Status: `Active`
  - `TravelGoBookings` — Partition key: `booking_id (S)` | Status: `Active`
- **SNS Topic & Subscription (`ap-southeast-2`):**
  - Topic: `TravelGoBookingAlerts` (`Standard`)
  - ARN: `arn:aws:sns:ap-southeast-2:060668531458:TravelGoBookingAlerts`
  - Confirmed Email: `abhaykaashyap@gmail.com`
- **IAM Role & EC2 Instance (`ap-southeast-2`):**
  - IAM Role: `TravelGoEC2Role` (`AmazonDynamoDBFullAccess`, `AmazonSNSFullAccess`)
  - EC2 Instance: `TravelGo-Server` (`i-07092988080bcad7a`, `t3.micro`, Amazon Linux 2023)
  - Public IPv4: `54.252.139.195`
  - Security Group: `sg-0a7acbe3b4518979f` (Inbound TCP `22` SSH, TCP `5000` Flask App)

## 3. Files Included in This Folder
- `README_FOR_TEAM_LEADER.md` — This handoff summary & URLs
- `Testing_Report.md` — Full Testing Report & Documentation (ready for Deliverable #6)
- `TravelGo_Source_Code.zip` — Clean Flask source code bundle (without secrets or cache files)

## 4. Quick Checklist for SkillWallet Uploads
- **Deliverable #4 (IAM Role and EC2 Instance):** Screenshot `TravelGoEC2Role` (attached policies), `TravelGo-Server` (`i-07092988080bcad7a` Running), and Security Group (`22` & `5000` inbound rules).
- **Deliverable #5 (Deployed TravelGo Application):** Screenshot `http://54.252.139.195:5000` in the browser showing the live app + `Storage Backend: AWS DynamoDB (boto3)`.
- **Deliverable #6 (Testing Report and Documentation):** Upload `Testing_Report.md` along with screenshots of DynamoDB `Explore items` (`TravelGousers`, `TravelGoBookings`) and the SNS booking confirmation/cancellation emails.
