# Waste Report System

ระบบรายงานปริมาณขยะจาก Google Form / Google Sheet สำหรับดูภาพรวม รายวัน และรายเดือน

## Features

- Dashboard สรุปยอดรวมทั้งหมด
- รายงานรายวัน พร้อมค้นหาตามวันที่และร้านค้า
- รายงานรายเดือน รวมยอดตามร้านค้า ไม่แยกรายวัน
- ดึงข้อมูลจาก Google Sheet ผ่าน CSV export
- API health check สำหรับตรวจสถานะระบบ
- Export ตารางเป็น CSV จากหน้าเว็บ

## Local Setup

1. ติดตั้ง dependency

```bash
pip install -r requirements.txt
```

2. คัดลอก `.env.example` เป็น `.env` แล้วแก้ค่าให้ตรงกับระบบจริง

```bash
cp .env.example .env
```

3. รันระบบ

```bash
python app.py
```

เปิดเว็บที่ `http://127.0.0.1:5000`

## Environment Variables

| Name | Description |
| --- | --- |
| `APP_ENV` | ใช้ `production` บน server จริง |
| `SECRET_KEY` | secret ของ Flask ควรตั้งเป็นค่ายาวและเดายาก |
| `GOOGLE_SHEET_ID` | ID ของ Google Sheet |
| `GOOGLE_SHEET_GID` | gid ของ sheet tab ที่ต้องการอ่าน |
| `GOOGLE_FORM_URL` | URL ของ Google Form สำหรับปุ่มใน sidebar |
| `CACHE_TTL_SECONDS` | เวลาจำ cache ก่อนดึงข้อมูลใหม่ |

## Deploy on Render

1. Push repository นี้ขึ้น GitHub
2. เข้า Render แล้วเลือก `New Web Service`
3. Connect repository
4. ตั้งค่า:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
   - Health Check Path: `/api/health`
5. เพิ่ม Environment Variables ตาม `.env.example`
6. Deploy

หลัง deploy ให้เปิด `/api/health` ถ้าเห็น `"source": "google_sheet"` แปลว่าดึงข้อมูลจริงได้

## Google Sheet Requirements

Sheet ต้องเปิดให้อ่าน CSV ได้ หรือแชร์แบบ Anyone with the link can view สำหรับวิธี public CSV

CSV URL ที่ระบบใช้:

```text
https://docs.google.com/spreadsheets/d/<GOOGLE_SHEET_ID>/export?format=csv&gid=<GOOGLE_SHEET_GID>
```

## API

- `GET /api/health`
- `GET /api/dashboard`
- `GET /api/daily?date=YYYY-MM-DD&store=...`
- `GET /api/monthly?month=YYYY-MM`
- `POST /api/refresh`
