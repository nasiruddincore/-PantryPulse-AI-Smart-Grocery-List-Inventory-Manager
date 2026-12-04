# Smart Grocery List & Inventory Manager

A full-stack Progressive Web App (PWA) for tracking pantry inventory per lot, monitoring item expiry dates, generating smart restock and recipe suggestions, tracking price history, and syncing a shared grocery list across household members.

## Architecture & Services

* **Frontend (`apps/web`):** Next.js (App Router) + Tailwind CSS + PWA (`manifest.webmanifest`, service worker, and offline list cache).
* **Backend API (`apps/api`):** NestJS + Prisma ORM + PostgreSQL + Redis + BullMQ (`digest` worker for scheduled expiry and low-stock checks).
* **Ingest Microservice (`apps/ingest`):** FastAPI service for receipt parsing (`/ocr/receipt`) and barcode lookups (`/barcode/{code}`).
* **Infrastructure (`infra/docker-compose.yml`):** Orchestrates PostgreSQL 16, Redis 7, `ingest`, `api`, and `web`.

## Folder Structure

* `apps/web` — Next.js frontend, PWA manifest/service worker, and UI pages (`/`, `/list`, `/pantry`, `/recipes`).
* `apps/api` — NestJS REST API, Prisma schema/seed (`prisma/schema.prisma`, `prisma/seed.ts`), unit conversion (`src/common/units.ts`), and BullMQ jobs (`src/jobs/worker.ts`).
* `apps/ingest` — FastAPI OCR and barcode lookup service (`app.py`, `requirements.txt`).
* `infra` — Docker Compose and infrastructure configuration (`docker-compose.yml`).

## Quick Start

### 1. Configure Environment Variables

Copy `.env.example` to `.env` in the project root and set your secrets:

```bash
cp .env.example .env