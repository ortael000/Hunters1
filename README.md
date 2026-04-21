# Hunters1 Monorepo - Browser RPG Prototype

This repository is a monorepo for a browser-based turn-based RPG prototype with:

- **Frontend:** React + TypeScript + Vite
- **Backend:** Node.js + Express + TypeScript
- **Database:** SQLite
- **ORM:** Prisma
- **Shared contracts/models:** `@hunters1/shared`
- **Tooling:** npm workspaces, ESLint, Prettier

## Repository Structure

```text
apps/
  frontend/    # React + Vite client
  backend/     # Express API + Prisma
packages/
  shared/      # Shared API contracts and game domain types
```

## Prerequisites

- Node.js 20+
- npm 10+

## Setup

1. Install dependencies from the repo root:

   ```bash
   npm install
   ```

2. Configure backend environment:

   ```bash
   cp apps/backend/.env.example apps/backend/.env
   ```

3. Generate Prisma client and create SQLite DB/migration:

   ```bash
   npm run prisma:generate -w @hunters1/backend
   npm run prisma:migrate -w @hunters1/backend
   ```

## Run locally

Open two terminals:

- Terminal 1 (backend):

  ```bash
  npm run dev -w @hunters1/backend
  ```

- Terminal 2 (frontend):

  ```bash
  npm run dev -w @hunters1/frontend
  ```

Frontend defaults to `http://localhost:5173` and backend to `http://localhost:3001`.

Set `VITE_API_URL` in `apps/frontend/.env` if your API host differs.

## Scripts

From repo root:

- `npm run dev` - run all workspace dev scripts
- `npm run build` - build all packages
- `npm run lint` - lint all packages
- `npm run format` - check formatting
- `npm run format:write` - apply formatting
