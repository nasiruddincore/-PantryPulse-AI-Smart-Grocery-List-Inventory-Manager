# 🛒 PantryPulse AI — Smart Grocery List & Inventory Manager

[![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![NestJS](https://img.shields.io/badge/NestJS-11-E0234E?style=for-the-badge&logo=nestjs&logoColor=white)](https://nestjs.com/)
[![Prisma](https://img.shields.io/badge/Prisma-6.x-2D3748?style=for-the-badge&logo=prisma&logoColor=white)](https://www.prisma.io/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/Redis-7-DC382D?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Python-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-15-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)](https://nextjs.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.40+-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)

> **Short Summary:** Track pantry lots, monitor expiry dates, auto-generate smart grocery lists from low stock and recipes, scan barcodes and receipts, and sync shared lists across households.

## 📖 Project Overview

**PantryPulse AI** is a full-stack grocery and inventory management system built for households, shared flats, hostel messes, and small food businesses. By separating capture, inventory tracking, list generation, scheduled jobs, and multi-interface frontends, it helps reduce food spoilage, avoid last-minute duplicate buys, and track price changes across stores.

The platform supports multi-member households, unit-aware stock tracking (`PIECE`, `G`, `KG`, `ML`, `L`, `TBSP`, `TSP`, `PACK`), lot-level expiration alerts, recipe ingredient expansion, receipt OCR / barcode lookups, daily BullMQ digest jobs, a Next.js PWA, and a Streamlit control dashboard.

---

## 🏗️ System Architecture & Folder Structure

```text
pantry-pulse-ai/
├── README.md
├── .env.example
├── package.json
├── apps/
│   ├── api/                  # NestJS + Prisma + BullMQ (Port 3001)
│   │   ├── prisma/
│   │   │   ├── schema.prisma
│   │   │   └── seed.ts
│   │   └── src/
│   │       ├── app.module.ts
│   │       ├── main.ts
│   │       ├── auth/
│   │       ├── households/
│   │       ├── inventory/
│   │       ├── list/
│   │       ├── recipes/
│   │       ├── prices/
│   │       ├── import/
│   │       ├── jobs/
│   │       │   └── worker.ts
│   │       └── common/
│   │           └── units.ts
│   ├── ingest/               # FastAPI Receipt OCR & Barcode Service (Port 8000)
│   │   ├── app.py
│   │   └── requirements.txt
│   ├── streamlit/            # Multi-color Streamlit Dashboard & Auto-Generator (Port 8501)
│   │   ├── app.py
│   │   └── requirements.txt
│   └── web/                  # Next.js PWA Frontend (Port 3000)
│       ├── next.config.ts
│       ├── package.json
│       ├── public/
│       │   ├── manifest.webmanifest
│       │   └── sw.js
│       └── app/
│           ├── layout.tsx
│           ├── page.tsx
│           ├── list/page.tsx
│           └── pantry/page.tsx
└── infra/
    └── docker-compose.yml

✨ Core Features

    Shared Households & Auth: JWT authentication, household creation/membership, and multi-tenant data isolation.

    Inventory Lots & Expiry Tracking: Track stock quantities, units, minQty thresholds, purchase dates, consumption, and lot expiration dates.

    Smart Auto-Grocery Generator: Automatically suggests and adds items based on low stock, upcoming expiries, and recipe ingredient packs—complete with item details (qty, unit, min_qty, category, aisle, store, est_price, expiry_date, source, checked).

    Barcode Lookup & Receipt OCR (/ocr/receipt, /barcode/{code}): Parse receipt items and resolve EAN/UPC barcodes to automate stock-in and price history logging.

    Price History & Store Aisles: Track recent prices per item and organize shopping items by store and aisle.

    Scheduled Jobs (BullMQ + Redis): Daily background jobs for expiry warnings and restock digests.

    Next.js PWA + Streamlit UI: Mobile-ready web app with offline support alongside a colorful Streamlit workspace.

💻 Run the Project in PowerShell

Set your project root variable once in PowerShell so every command runs cleanly without path typos:
PowerShell

$ProjectRoot = "F:\IIT DELHI-1\IIP Project- Fullstack development-2026\smart-grocery-manager"
Set-Location $ProjectRoot

1. Environment Setup
PowerShell

Set-Location $ProjectRoot
if (-not (Test-Path ".env")) { Copy-Item ".env.example" ".env" }
if (-not (Test-Path ".\apps\api\.env")) { Copy-Item ".env.example" ".\apps\api\.env" }

2. Start Infrastructure (PostgreSQL & Redis via Docker)
PowerShell

Set-Location $ProjectRoot
docker compose -f ".\infra\docker-compose.yml" up -d db redis

3. Terminal 1 — NestJS API & Prisma (apps\api)
PowerShell

Set-Location "$ProjectRoot\apps\api"
npm install
npx prisma@6 generate
npx prisma@6 migrate dev --name init
npm run start:dev

4. Terminal 2 — FastAPI Ingest Service (apps\ingest)

    Note: On Windows systems where .exe shims are blocked by Application Control, invoke Python modules directly via python -m.

PowerShell

Set-Location "$ProjectRoot\apps\ingest"
python -m pip install -r requirements.txt
python -m uvicorn app:app --reload --port 8000

5. Terminal 3 — Next.js PWA (apps\web)
PowerShell

Set-Location "$ProjectRoot\apps\web"
npm install
npm run dev

6. Terminal 4 — Streamlit Dashboard (apps\streamlit)
PowerShell

Set-Location "$ProjectRoot\apps\streamlit"
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.port 8501

7. Full Stack via Docker Compose (Alternative)
PowerShell

Set-Location $ProjectRoot
docker compose -f ".\infra\docker-compose.yml" up --build

🌐 Service URLs & Endpoints

    Next.js PWA: http://localhost:3000

    NestJS API: http://localhost:3001 (/auth, /households, /inventory, /list, /recipes, /prices, /import)

    FastAPI Ingest: http://127.0.0.1:8000 (/health, /ocr/receipt, /barcode/{code})

    Streamlit Dashboard: http://localhost:8501
