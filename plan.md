# Office Seat Reservation — Build Specification

This is a **reference plan for you to implement**. It defines what to build, not a task list for an agent. Work through it at your own pace.

---

## Your goal (Phase 1)

A **menu-driven console app** (stdlib Python only) that manages office layout and seat bookings with **flexible start/end datetimes**. Data lives **in memory** (dicts/lists)—no framework, no database, no auth.

**Done when you can:**
- Run `python main.py` and use numbered menus
- Create **floors → desks → seats** and **users**
- **Book, list, view, and cancel** reservations
- See validation errors when rules are violated (overlap, inactive seat, bad times, etc.)
- Keep domain logic out of the CLI so FastAPI can reuse it later

**Not in Phase 1:** FastAPI, database, login, notifications, recurring bookings.

---

## Entity relationships

```mermaid
erDiagram
    Floor ||--o{ Desk : contains
    Desk ||--o{ Seat : contains
    User ||--o{ Reservation : makes
    Seat ||--o{ Reservation : booked_on

    Floor {
        string id PK
        string name
        int floor_number
    }
    Desk {
        string id PK
        string floor_id FK
        string label
    }
    Seat {
        string id PK
        string desk_id FK
        string label
        bool is_active
    }
    User {
        string id PK
        string name
        string email
    }
    Reservation {
        string id PK
        string seat_id FK
        string user_id FK
        datetime start_at
        datetime end_at
        enum status
    }
```

---

## Domain models

Use **`@dataclass`** in a `models/` package. Pure data + light validation only—no `print`, no file I/O, no HTTP.

**IDs:** `str` UUIDs everywhere (`uuid.uuid4()`). Stable when you add a DB later.

**Timestamps:** timezone-aware `datetime` (pick one office timezone in `config.py` and stick to it).

### `ReservationStatus` (enum)

```python
class ReservationStatus(Enum):
    ACTIVE = "active"
    CANCELLED = "cancelled"
```

Use status instead of deleting reservations—matches future DB behavior.

---

### `Floor`

| Field | Type | Notes |
|-------|------|-------|
| `id` | `str` | UUID |
| `name` | `str` | e.g. `"Ground floor"` |
| `floor_number` | `int` | Sort order |

---

### `Desk`

| Field | Type | Notes |
|-------|------|-------|
| `id` | `str` | UUID |
| `floor_id` | `str` | Must reference an existing floor |
| `label` | `str` | e.g. `"Desk-12"` |

---

### `Seat`

| Field | Type | Notes |
|-------|------|-------|
| `id` | `str` | UUID |
| `desk_id` | `str` | Must reference an existing desk |
| `label` | `str` | e.g. `"A"`, `"Left"` |
| `is_active` | `bool` | `False` → cannot be booked |

Optional: store `floor_id` on `Seat` as denormalized field for faster listing—otherwise resolve via `desk.floor_id` in a service.

**Display name (computed, not stored):** `"{floor_name} / {desk_label} / {seat_label}"`

---

### `User`

| Field | Type | Notes |
|-------|------|-------|
| `id` | `str` | UUID |
| `name` | `str` | |
| `email` | `str` | Unique across all users |

Represents an employee. No password yet—just identity for bookings.

---

### `Reservation`

| Field | Type | Notes |
|-------|------|-------|
| `id` | `str` | UUID |
| `seat_id` | `str` | |
| `user_id` | `str` | |
| `start_at` | `datetime` | Inclusive start |
| `end_at` | `datetime` | Exclusive or inclusive—pick one and document it; exclusive end is easier for overlap math |
| `status` | `ReservationStatus` | Only `ACTIVE` reservations block a seat |

**Model-level validation (in `__post_init__` or a factory method):**
- `start_at < end_at`
- Both datetimes are timezone-aware

---

## Business rules

Put all rules in **services**, not in the CLI or models (except basic field validation on models).

| Rule | Behavior |
|------|----------|
| Time order | `start_at < end_at` |
| Office hours | Both times within configured hours (e.g. 08:00–18:00) on their calendar dates |
| Active seat | Reject booking if `seat.is_active is False` |
| No seat overlap | Two `ACTIVE` reservations on the same `seat_id` must not overlap |
| No user double-book | Same user cannot have two overlapping `ACTIVE` reservations (recommended) |
| Cancel | Set `status = CANCELLED`; slot becomes free |
| Unique email | At most one `User` per email |
| Referential integrity | `desk.floor_id`, `seat.desk_id`, `reservation.seat_id` / `user_id` must exist |

**Overlap formula** (half-open intervals `[start, end)`):

```
A overlaps B  iff  A.start_at < B.end_at  and  B.start_at < A.end_at
```

Only compare against reservations where `status == ACTIVE`.

**Custom exceptions** (small module, e.g. `exceptions.py`):

| Exception | When |
|-----------|------|
| `NotFoundError` | ID does not exist |
| `ValidationError` | Bad times, office hours, inactive seat |
| `SeatNotAvailableError` | Overlap on seat |
| `DuplicateEmailError` | Second user with same email |

CLI catches these and prints messages. Later, FastAPI maps them to 404/409/422.

---

## Layer responsibilities

```mermaid
flowchart TB
    subgraph presentation [Presentation]
        CLI[cli/ - menus and input]
    end
    subgraph application [Application - reuse in FastAPI]
        LS[LayoutService]
        US[UserService]
        RS[ReservationService]
    end
    subgraph domain [Domain]
        Models[models/]
    end
    subgraph persistence [Persistence - swappable]
        Repos[repositories/in_memory/]
    end
    CLI --> LS
    CLI --> US
    CLI --> RS
    LS --> Models
    LS --> Repos
    US --> Models
    US --> Repos
    RS --> Models
    RS --> Repos
```

| Layer | Responsibility | Must NOT do |
|-------|----------------|-------------|
| **models/** | Data shapes, enum, basic field checks | Business rules, I/O, storage |
| **repositories/** | Save/load entities; query by ID, list, find overlaps | Overlap validation, office hours |
| **services/** | Business rules, orchestration | `input()`, `print()` |
| **cli/** | Menus, parse user input, call services, display | Business logic |
| **config.py** | Office hours, timezone constants | — |

---

## Repository interfaces

Define **Protocols** (or ABCs) in `repositories/protocols.py`. Implement with in-memory dicts in `repositories/in_memory/`.

Each repo typically exposes:

- `get(id) -> Entity | None`
- `get_by_id(id) -> Entity` (raises `NotFoundError`) — optional sugar
- `list() -> list[Entity]`
- `add(entity) -> Entity`
- `save(entity) -> Entity` — for updates (cancel reservation)

**ReservationRepository** also needs:

```python
find_overlapping(
    seat_id: str,
    start_at: datetime,
    end_at: datetime,
    exclude_reservation_id: str | None = None,
) -> list[Reservation]
```

Filter to `status == ACTIVE` inside the repo or service—pick one place and stay consistent.

**Storage shape option A (simple):** one `InMemoryStore` dataclass holding five dicts keyed by ID.

**Storage shape option B:** separate repo classes each owning their dict—easier to reason about early on.

---

## Services (what each one owns)

### `LayoutService`
- Create/list floors, desks, seats
- Deactivate a seat (`is_active = False`)
- Resolve display path: floor → desk → seat

### `UserService`
- Create/list users
- Enforce unique email

### `ReservationService`
- `book(seat_id, user_id, start_at, end_at) -> Reservation`
- `cancel(reservation_id) -> Reservation`
- `list_for_user(user_id) -> list[Reservation]`
- `list_for_seat(seat_id) -> list[Reservation]`
- `find_available_seats(start_at, end_at) -> list[Seat]` — all active seats with no overlapping active reservation

Inject repos via constructor so FastAPI can wire them later:

```python
class ReservationService:
    def __init__(
        self,
        reservations: ReservationRepository,
        seats: SeatRepository,
        users: UserRepository,
        office_hours: OfficeHours,  # small config object
    ): ...
```

---

## Project layout

```
seat_reserve/
├── main.py
├── config.py                 # OFFICE_OPEN, OFFICE_CLOSE, TIMEZONE
├── exceptions.py
├── models/
│   ├── __init__.py
│   ├── floor.py
│   ├── desk.py
│   ├── seat.py
│   ├── user.py
│   └── reservation.py
├── repositories/
│   ├── protocols.py
│   └── in_memory/
│       ├── store.py
│       ├── floor_repo.py
│       ├── desk_repo.py
│       ├── seat_repo.py
│       ├── user_repo.py
│       └── reservation_repo.py
├── services/
│   ├── layout_service.py
│   ├── user_service.py
│   └── reservation_service.py
├── cli/
│   ├── menus.py
│   └── prompts.py            # datetime parsing helpers
└── seed.py                   # demo data for manual testing
```

**Dependencies:** Python 3.11+ stdlib only.

---

## Console menus (UX sketch)

1. Manage layout — list/add floors, desks, seats
2. Manage users — list/add users
3. Find available seats — enter start/end → list free seats
4. Book a seat — user + seat + times
5. My reservations — by email or user ID
6. Cancel reservation — by reservation ID
7. Exit

CLI flow: read string → parse → call service → print result or error message.

---

## Seed data (for manual testing)

- 2 floors (`Ground`, `First`)
- 2–3 desks per floor, 2 seats per desk
- 2–3 users
- 1 existing active reservation (so you can verify overlap rejection)

---

## Suggested build order

1. Models + `ReservationStatus` + exceptions
2. In-memory repos + protocols
3. Services (reservation logic last—it depends on the others)
4. `seed.py` + smoke-test services from a tiny script
5. CLI menus wired to services
6. Manual scenarios: book, overlap fail, cancel, find available

If you add tests, test **services** first—they hold the real logic.

---

## Future phases (context only — do not build yet)

| Phase | You add | You keep |
|-------|---------|----------|
| **1 — Console** | CLI, in-memory repos | Models, services, repo protocols |
| **2 — FastAPI, no DB** | Routes, Pydantic `schemas/`, dependency injection | Domain + services |
| **3 — FastAPI + DB** | SQLAlchemy/SQLModel repos, migrations | Models (mostly), services, API contract |

In Phase 2, add **`schemas/`** (Pydantic) separate from **`models/`** (dataclasses). Map between them in route handlers or a thin mapper—never replace domain models with Pydantic models inside `models/`.
