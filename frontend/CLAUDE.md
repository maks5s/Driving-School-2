# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

React + Vite frontend for a driving school management web application. The backend is a separate FastAPI service running at `http://localhost:8000`. Full backend API documentation (all endpoints, request/response schemas, auth flows) is in `API_DOCS.md`.

## Commands

```bash
npm run dev       # start dev server (Vite HMR)
npm run build     # production build
npm run lint      # ESLint
npm run preview   # preview production build
```

## Tech stack

| Library | Purpose |
|---------|---------|
| React 19 + Vite | UI framework + build tool |
| React Router DOM | Client-side routing |
| Material UI (`@mui/material`) | Component library |
| Tailwind CSS v4 (via `@tailwindcss/vite`) | Utility CSS — configured in `vite.config.js`, imported at the top of `src/index.css` |
| Axios | HTTP client for backend API calls |
| jwt-decode | Decode JWT access token to read role/claims |
| react-toastify | Toast notifications |
| react-select | Enhanced select/multi-select inputs |

## Architecture

### Directory structure (planned)

```
src/
  pages/          # one file per route/screen (e.g. SchedulePage.jsx, ProfilePage.jsx)
  components/     # shared UI pieces reused across pages (e.g. Header.jsx)
  api/            # axios instance + per-resource API call functions
  contexts/       # React contexts (auth state, current user)
  App.jsx         # router setup and top-level layout
  main.jsx        # entry point
```

### Auth model

- JWT Bearer token obtained from `POST /api/auth/login`, valid 7 days.
- Token stored in `localStorage`; decoded with `jwt-decode` to extract role (`admin` / `instructor` / `student`).
- Three roles control access: `admin` (full management), `instructor` (own profile + schedule), `student` (registration, requests, schedule, tests).
- Email must be verified before most protected endpoints become accessible.

### Key domain entities

| Entity | Description |
|--------|-------------|
| **User** | Base account with role; students and instructors extend it with details |
| **Category** | Driver licence category (e.g. B); defines theory lesson count/duration |
| **Transmission** | Gearbox type (e.g. Manual, Automatic) |
| **CategoryTransmission** | Category + transmission combination; defines practice lesson count and is what students apply for |
| **Group** | Theory study group — links an instructor, category, and one or more transmissions |
| **StudyRequest** | Student's application to enrol (`pending` → `accepted`/`rejected`); acceptance auto-creates a StudyPlan |
| **StudyPlan** | Links a student to a group for a specific category+transmission; tracks theory/practice completion |
| **GroupSchedule** | Theory lesson slots for a group (cabinet + instructor + datetime) |
| **PracticeSchedule** | Individual practice lesson slots for a student (vehicle + instructor + datetime) |
| **Cabinet** | Physical classroom used for theory lessons |
| **Vehicle** | Car used for practice lessons |
| **Test** | Theory exam question with multilingual text and optional image |

### Schedule generation flow (two-step for both theory and practice)

1. **Generate** — `POST /api/group-schedules/generate` or `POST /api/practice-schedules/generate` returns a proposed list of slots (not persisted).
2. Edit individual slots via the `parameters` endpoints to get available times/resources for a specific date.
3. **Confirm** — `POST /api/groups/{id}/schedule/confirm` or `POST /api/study-plans/{id}/practice-schedule/confirm` persists the slots.

### API base URL

`http://localhost:8000` — all endpoints are prefixed with `/api`. Static test images are served from `/static/<filename>`.

## Coding rules

- **Language**: All UI text (labels, buttons, placeholders, validation messages, toast messages, page content) must be in **Ukrainian**.
- **Styles**: Use **Tailwind CSS utility classes only**. Do not write custom CSS classes in `index.css` or any other stylesheet. `index.css` contains only the Tailwind import (`@import "tailwindcss"`) and a minimal base reset. All visual styling is done inline via Tailwind utilities on JSX elements.
