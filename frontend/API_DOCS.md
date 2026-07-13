# API Documentation — Driving School Backend

> **Base URL:** `http://localhost:8000`  
> **API prefix:** `/api`  
> **Всі ендпойнти доступні за адресою:** `http://localhost:8000/api/<path>`  
> **Статичні файли (зображення тестів):** `http://localhost:8000/static/<filename>`

---

## Автентифікація

Всі захищені ендпойнти вимагають JWT Bearer token у заголовку:

```
Authorization: Bearer <access_token>
```

Токен отримується через `POST /api/auth/login` і діє **7 днів**.

### Ролі
| Роль | Опис |
|------|------|
| `admin` | Адміністратор — повний доступ до управління |
| `instructor` | Інструктор — доступ до свого профілю та розкладу |
| `student` | Студент — реєстрація, заявки, розклад, тести |

У документації позначення:
- **[PUBLIC]** — без автентифікації
- **[VERIFIED]** — будь-який верифікований (email підтверджений) користувач
- **[STUDENT]** — тільки студент
- **[INSTRUCTOR]** — тільки інструктор
- **[ADMIN]** — тільки адміністратор

---

## Загальні структури (повторювані типи)

### Пагінація (query-параметри)
| Параметр | Тип | За замовч. | Опис |
|----------|-----|-----------|------|
| `page_size` | int (1–100) | `10` | Кількість елементів на сторінці |
| `page_number` | int (≥1) | `1` | Номер сторінки |

### UserReadSchema
```json
{
  "id": 1,
  "email": "user@example.com",
  "first_name": "Іван",
  "last_name": "Петренко",
  "patronymic": "Олексійович",
  "birthday": "2000-05-15",
  "role_id": 2,
  "is_active": true,
  "is_email_verified": true
}
```

---

## 1. Auth — Автентифікація

### `POST /api/auth/register` [PUBLIC]
Реєстрація студента. Після реєстрації надсилається лист для підтвердження email.

**Request body:**
```json
{
  "email": "student@example.com",
  "first_name": "Іван",
  "last_name": "Петренко",
  "patronymic": "Олексійович",
  "birthday": "2000-05-15",
  "password": "pass1234"
}
```

| Поле | Тип | Валідація |
|------|-----|-----------|
| `email` | string | унікальний, max 255 |
| `first_name` | string | 1–50 символів |
| `last_name` | string | 1–50 символів |
| `patronymic` | string \| null | 1–50 символів |
| `birthday` | date | ≤ сьогодні − 16 років |
| `password` | string | 4–60 символів |

**Response** `201 Created` → `UserReadSchema`

---

### `POST /api/auth/register/instructor` [ADMIN]
Реєстрація інструктора адміністратором. Пароль генерується автоматично та надсилається на email.

**Request body:**
```json
{
  "email": "instructor@example.com",
  "first_name": "Олена",
  "last_name": "Коваль",
  "patronymic": null,
  "birthday": "1985-03-20"
}
```

**Response** `201 Created` → `UserReadSchema`

---

### `POST /api/auth/login` [PUBLIC]
Авторизація. Повертає JWT access token.

**Request body:**
```json
{
  "email": "user@example.com",
  "password": "pass1234"
}
```

**Response** `200 OK`:
```json
{
  "access_token": "eyJhbGci...",
  "token_type": "Bearer"
}
```

> Якщо email не підтверджено — надсилається повторний лист верифікації.

---

### `POST /api/auth/verify-email/{token}` [PUBLIC]
Підтвердження email за токеном з листа.

**Path params:**
- `token` — рядок-токен з email

**Response** `204 No Content`

---

## 2. Users — Профіль користувача

### `GET /api/users/admins/me` [ADMIN]
Повертає профіль поточного адміністратора.

**Response** `200 OK` → `UserReadSchema`

---

### `GET /api/users/students/me` [STUDENT]
Повертає профіль поточного студента з деталями навчання.

**Response** `200 OK` → `StudentDetailsSchema`:
```json
{
  "student_id": 5,
  "email": "student@example.com",
  "first_name": "Іван",
  "last_name": "Петренко",
  "patronymic": "Олексійович",
  "birthday": "2000-05-15",
  "is_active": true,
  "is_email_verified": true,
  "needs_practice": true,
  "study_plans": [
    {
      "id": 3,
      "group_id": 1,
      "group_name": "Група А-2024",
      "category_id": 2,
      "transmission_id": 1,
      "category_transmission_name": "B Механіка",
      "passed_theory": false,
      "passed_practice": false,
      "has_practice_schedule": true
    }
  ]
}
```

---

### `GET /api/users/instructors/me` [INSTRUCTOR]
Повертає профіль поточного інструктора з кваліфікаціями.

**Response** `200 OK` → `InstructorDetailsSchema`:
```json
{
  "instructor_id": 2,
  "email": "instructor@example.com",
  "first_name": "Олена",
  "last_name": "Коваль",
  "patronymic": null,
  "birthday": "1985-03-20",
  "is_active": true,
  "is_email_verified": true,
  "qualifications": [
    {
      "category_id": 1,
      "transmission_id": 2,
      "category_transmission_name": "B Автомат"
    }
  ]
}
```

---

### `PUT /api/users/me` [VERIFIED]
Оновлення профілю поточного користувача.

**Request body:**
```json
{
  "email": "new@example.com",
  "first_name": "Іван",
  "last_name": "Петренко",
  "patronymic": "Олексійович",
  "birthday": "2000-05-15"
}
```

**Response** `200 OK` → `UserReadSchema`

---

### `PUT /api/users/me/password` [VERIFIED]
Зміна пароля поточного користувача.

**Request body:**
```json
{
  "old_password": "oldpass123",
  "new_password": "newpass456"
}
```

**Response** `200 OK` → `UserReadSchema`

---

### `GET /api/users/{email}` [PUBLIC]
Пошук користувача за email.

**Path params:**
- `email` — валідний email-адрес

**Response** `200 OK` → `UserReadSchema`

---

## 3. Students — Студенти

### `GET /api/students/` [ADMIN]
Список студентів з пагінацією та фільтрацією.

**Query params:**
| Параметр | Тип | Опис |
|----------|-----|------|
| `search` | string \| null | Пошук по email, імені, прізвищу |
| `category_id` | int \| null | Фільтр за категорією |
| `transmission_id` | int \| null | Фільтр за типом КПП |
| `is_studying` | bool \| null | Фільтр — навчається зараз |
| `only_without_schedule` | bool | `false` — тільки ті, хто без практичного розкладу |
| `sort_by` | `email` \| `last_name` \| `first_name` | `email` |
| `sort_order` | `asc` \| `desc` | `asc` |
| `page_size` | int | `10` |
| `page_number` | int | `1` |

**Response** `200 OK`:
```json
{
  "students": [
    {
      "student_id": 5,
      "email": "student@example.com",
      "first_name": "Іван",
      "last_name": "Петренко",
      "patronymic": "Олексійович",
      "birthday": "2000-05-15",
      "is_active": true,
      "is_email_verified": true,
      "needs_practice": true
    }
  ],
  "total_students": 42
}
```

---

### `GET /api/students/all` [ADMIN]
Список студентів.

**Response** `200 OK`:
```json
[
    {
      "id": 5,
      "role_id": 3,
      "email": "student@example.com",
      "first_name": "Іван",
      "last_name": "Петренко",
      "patronymic": "Олексійович",
      "birthday": "2000-05-15",
      "is_active": true,
      "is_email_verified": true
    }
  ]
```

---

### `GET /api/students/{student_id}` [ADMIN]
Деталі конкретного студента з планами навчання.

**Path params:**
- `student_id` — id студента

**Response** `200 OK` → `StudentDetailsSchema` (div. вище)

---

### `GET /api/students/{student_id}/requests` [STUDENT]
Заявки на навчання конкретного студента.

> Студент може переглядати лише свої заявки.

**Path params:**
- `student_id` — id студента

**Response** `200 OK` → `list[StudyRequestSchema]`:
```json
[
  {
    "id": 1,
    "student_id": 5,
    "category_id": 2,
    "transmission_id": 1,
    "request_status": "pending"
  }
]
```

---

### `GET /api/students/requests` [ADMIN]
Всі заявки студентів з пагінацією.

**Query params:**
| Параметр | Тип | Опис |
|----------|-----|------|
| `request_status` | `pending` \| `accepted` \| `rejected` \| null | Фільтр за статусом |
| `page_size` | int | `10` |
| `page_number` | int | `1` |

**Response** `200 OK`:
```json
{
  "study_requests": [
    {
      "id": 1,
      "student_id": 5,
      "category_id": 2,
      "transmission_id": 1,
      "request_status": "pending",
      "email": "student@example.com",
      "student_initials": "Петренко І. О.",
      "category_transmission_name": "B Механіка"
    }
  ],
  "total_study_requests": 10
}
```

---

### `POST /api/students/requests` [STUDENT]
Створення заявки на навчання.

**Request body:**
```json
{
  "student_id": 5,
  "category_id": 2,
  "transmission_id": 1,
  "request_status": "pending"
}
```

> `request_status` за замовчуванням `"pending"`, поле не обов'язкове.

**Response** `201 Created` → `StudyRequestSchema`

---

### `PATCH /api/students/requests/{request_id}` [ADMIN]
Обробка заявки: прийняти або відхилити. При прийнятті — автоматично створюється `StudyPlan` і студента зараховують до вказаної групи.

**Path params:**
- `request_id` — id заявки

**Request body:**
```json
{
  "request_status": "accepted",
  "group_id": 3
}
```

| Поле | Тип | Опис |
|------|-----|------|
| `request_status` | `accepted` \| `rejected` | Нове значення статусу |
| `group_id` | int \| null | Обов'язковий при `accepted`; id групи для зарахування |

**Response** `200 OK` → `StudyRequestSchema`

---

### `PATCH /api/students/plans/{plan_id}` [ADMIN]
Оновлення плану навчання студента (відмітка про проходження теорії/практики).

**Path params:**
- `plan_id` — id плану навчання

**Request body:**
```json
{
  "passed_theory": true,
  "passed_practice": false
}
```

**Response** `200 OK`:
```json
{
  "id": 3,
  "student_id": 5,
  "category_id": 2,
  "transmission_id": 1,
  "group_id": 1,
  "passed_theory": true,
  "passed_practice": false
}
```

---

## 4. Instructors — Інструктори

### `GET /api/instructors/` [ADMIN]
Список інструкторів з пагінацією.

**Query params:**
| Параметр | Тип | Опис |
|----------|-----|------|
| `search` | string \| null | Пошук по email, імені, прізвищу |
| `category_id` | int \| null | Фільтр за кваліфікаційною категорією |
| `transmission_id` | int \| null | Фільтр за кваліфікаційним типом КПП |
| `sort_by` | `email` \| `last_name` \| `first_name` | `email` |
| `sort_order` | `asc` \| `desc` | `asc` |
| `page_size` | int | `10` |
| `page_number` | int | `1` |

**Response** `200 OK`:
```json
{
  "instructors": [
    {
      "instructor_id": 2,
      "email": "instructor@example.com",
      "first_name": "Олена",
      "last_name": "Коваль",
      "patronymic": null,
      "birthday": "1985-03-20",
      "is_active": true,
      "is_email_verified": true
    }
  ],
  "total_instructors": 5
}
```

---

### `GET /api/instructors/all` [ADMIN]
Список інструкторів.

**Response** `200 OK`:
```json
[
    {
      "id": 5,
      "role_id": 2,
      "email": "instructor@example.com",
      "first_name": "Іван",
      "last_name": "Петренко",
      "patronymic": "Олексійович",
      "birthday": "2000-05-15",
      "is_active": true,
      "is_email_verified": true
    }
  ]
```

---

### `GET /api/instructors/by-qualification/categories/{category_id}` [ADMIN]
Список інструкторів яка мають категорію.

**Response** `200 OK`:
```json
[
    {
      "id": 5,
      "role_id": 2,
      "email": "instructor@example.com",
      "first_name": "Іван",
      "last_name": "Петренко",
      "patronymic": "Олексійович",
      "birthday": "2000-05-15",
      "is_active": true,
      "is_email_verified": true
    }
  ]
```

---

### `GET /api/instructors/by-qualification/categories/{category_id}/transmissions/{transmission_id}` [ADMIN]
Список інструкторів.

**Response** `200 OK`:
```json
[
    {
      "id": 5,
      "role_id": 2,
      "email": "instructor@example.com",
      "first_name": "Іван",
      "last_name": "Петренко",
      "patronymic": "Олексійович",
      "birthday": "2000-05-15",
      "is_active": true,
      "is_email_verified": true
    }
  ]
```

---

### `GET /api/instructors/{instructor_id}` [ADMIN]
Деталі інструктора з кваліфікаціями.

**Response** `200 OK` → `InstructorDetailsSchema` (div. вище)

---

### `POST /api/instructors/{instructor_id}/qualifications` [ADMIN]
Додавання кваліфікації інструктору (дозволяє проводити заняття з певної категорії+КПП).

**Request body:**
```json
{
  "category_id": 2,
  "transmission_id": 1
}
```

**Response** `201 Created`:
```json
{
  "instructor_id": 2,
  "category_id": 2,
  "transmission_id": 1
}
```

---

### `DELETE /api/instructors/{instructor_id}/qualifications/{category_id}/{transmission_id}` [ADMIN]
Видалення кваліфікації інструктора.

**Path params:**
- `instructor_id`
- `category_id`
- `transmission_id`

**Response** `204 No Content`

---

## 5. Groups — Навчальні групи

### `GET /api/groups/` [ADMIN]
Список груп з пагінацією.

**Query params:**
| Параметр | Тип | Опис |
|----------|-----|------|
| `search` | string \| null | Пошук за назвою групи |
| `category_id` | int \| null | Фільтр за категорією |
| `study_status` | `created` \| `studying` \| `finished` \| null | Фільтр за статусом |
| `only_without_schedule` | bool | `false` — тільки групи без розкладу |
| `sort_order` | `asc` \| `desc` | `asc` |
| `page_size` | int | `10` |
| `page_number` | int | `1` |

**Response** `200 OK`:
```json
{
  "groups": [
    {
      "id": 1,
      "name": "Група А-2024",
      "category_name": "B",
      "created_date": "2024-09-01",
      "study_status": "studying",
      "needs_schedule": false,
      "max_students": 20,
      "current_students_count": 10
    }
  ],
  "total_groups": 8
}
```

---

### `GET /api/groups/all` [ADMIN]
Список груп.

**Response** `200 OK`:
```json
[
    {
  "id": 1,
  "name": "Група А-2024",
  "instructor_id": 4,
  "category_id": 1,
  "created_date": "2024-09-01",
  "study_status": "studying",
  "theory_lessons_amount": 20,
  "theory_lesson_duration": "02:00:00"
}
  ]
```

---

### `GET /api/groups/created/categories/{category_id}/transmissions/{transmission_id}` [ADMIN]
Список груп зі статусом created, певної категорії та що мають певну трансмісію.

**Response** `200 OK`:
```json
[
    {
  "id": 1,
  "name": "Група А-2024",
  "instructor_id": 4,
  "category_id": 1,
  "created_date": "2024-09-01",
  "study_status": "studying",
  "theory_lessons_amount": 20,
  "theory_lesson_duration": "02:00:00"
}
  ]
```

---

### `GET /api/groups/{group_id}` [ADMIN]
Деталі групи разом з параметрами практичних занять.

**Response** `200 OK`:
```json
{
  "id": 1,
  "name": "Група А-2024",
  "category_name": "B",
  "created_date": "2024-09-01",
  "study_status": "studying",
  "needs_schedule": false,
  "theory_lessons_amount": 20,
  "theory_lesson_duration": "02:00:00",
  "max_students": 20,
  "current_students_count": 10,
  "practice_studies": [
    {
      "transmission_id": 1,
      "transmission_name": "Механіка",
      "practice_lessons_amount": 20,
      "practice_lesson_duration": "02:00:00"
    }
  ]
}
```

---

### `POST /api/groups/` [ADMIN]
Створення нової навчальної групи.

**Request body:**
```json
{
  "name": "Група Б-2024",
  "instructor_id": 2,
  "category_id": 1,
  "transmission_ids": [1, 2],
  "max_students": 20
}
```

| Поле | Тип | Опис |
|------|-----|------|
| `name` | string (1–50) | Назва групи |
| `instructor_id` | int | id інструктора групи |
| `category_id` | int | id категорії навчання |
| `transmission_ids` | int[] (≥1) | Масив id типів КПП для практичних занять |
| `max_students` | int (≥1) | Максимальна Кількість студентів в групі |

**Response** `201 Created`:
```json
{
  "id": 2,
  "name": "Група Б-2024",
  "instructor_id": 2,
  "category_id": 1,
  "created_date": "2024-09-01",
  "study_status": "created",
  "theory_lessons_amount": 20,
  "theory_lesson_duration": "02:00:00",
  "max_students": 20
}
```

---

### `PUT /api/groups/{group_id}` [ADMIN]
Оновлення групи (зміна інструктора, статусу навчання).

**Request body:**
```json
{
  "name": "Група Б-2024 оновлена",
  "instructor_id": 3,
  "study_status": "studying"
}
```

| Поле | Тип | Допустимі значення |
|------|-----|-------------------|
| `study_status` | string | `created`, `studying`, `finished` |
| `max_students` | int (≥1) | Максимальна Кількість студентів в групі |

**Response** `200 OK` → `GroupSchema`

---

## 6. Group Schedules — Розклад теоретичних занять

Двоетапний процес: спочатку **генерація** пропозиції, потім **підтвердження**.  
Є також можливість **редагувати** окремі слоти після збереження.

---

### `POST /api/group-schedules/generate` [ADMIN]
Генерація пропозиції розкладу для групи (не зберігає в БД).

**Request body:**
```json
{
  "group_id": 1,
  "start_date": "2024-09-02",
  "end_date": "2024-12-20",
  "schedules_per_day": 1,
  "include_weekends": false
}
```

**Response** `200 OK` — список слотів:
```json
[
  {
    "date": "2024-09-02",
    "start_time": "09:00:00",
    "end_time": "11:00:00",
    "cabinet": {
      "id": 1,
      "name": "Кабінет 101",
      "is_active": true
    },
    "instructor": {
      "id": 2,
      "email": "instructor@example.com",
      "first_name": "Олена",
      "last_name": "Коваль",
      "patronymic": null,
      "birthday": "1985-03-20",
      "role_id": 3,
      "is_active": true,
      "is_email_verified": true
    }
  }
]
```

---

### `POST /api/groups/{group_id}/schedule/parameters` [ADMIN]
Отримати доступні часові слоти, кабінети та інструкторів для конкретної дати (використовується при редагуванні слоту в процесі генерації).

**Path params:**
- `group_id`

**Request body:**
```json
{
  "date": "2024-09-03",
  "start_time": null,
  "cabinet_id": null,
  "instructor_id": null,
  "other_schedules": [
    {
      "date": "2024-09-02",
      "start_time": "09:00:00",
      "end_time": "11:00:00",
      "cabinet_id": 1,
      "instructor_id": 2
    }
  ]
}
```

> `other_schedules` — список вже обраних (несохранених) слотів поточної генерації, що враховуються при пошуку вільних ресурсів.

**Response** `200 OK`:
```json
{
  "start_times": ["08:00:00", "10:00:00", "14:00:00"],
  "cabinets": [{ "id": 1, "name": "Кабінет 101", "is_active": true }],
  "instructors": [{ "id": 2, ... }]
}
```

---

### `POST /api/group-schedules/{schedule_id}/parameters` [ADMIN, INSTRUCTOR]
Отримати доступні ресурси для редагування вже збереженого практичного слоту.

**Path params:**
- `schedule_id` — id існуючого практичного заняття

**Request body:**
```json
{
  "date": "2024-10-05",
  "start_time": null,
  "vehicle_id": null,
  "instructor_id": null,
  "other_schedules": null
}
```

**Response** `200 OK` → `FreeGroupScheduleParametersSchema` (div. вище)

---

### `POST /api/groups/{group_id}/schedule/confirm` [ADMIN]
Підтвердження та збереження розкладу групи.

**Path params:**
- `group_id`

**Request body** — масив слотів:
```json
[
  {
    "date": "2024-09-02",
    "start_time": "09:00:00",
    "end_time": "11:00:00",
    "cabinet_id": 1,
    "instructor_id": 2
  }
]
```

**Response** `201 Created` → `list[GroupScheduleSchema]`:
```json
[
  {
    "id": 10,
    "group_id": 1,
    "date": "2024-09-02",
    "start_time": "09:00:00",
    "end_time": "11:00:00",
    "cabinet_id": 1,
    "instructor_id": 2
  }
]
```

---

### `PUT /api/group-schedules/{schedule_id}/admin` [ADMIN]
Редагування одного збереженого слоту розкладу групи.

**Path params:**
- `schedule_id`

**Request body:**
```json
{
  "date": "2024-09-03",
  "start_time": "10:00:00",
  "end_time": "12:00:00",
  "cabinet_id": 2,
  "instructor_id": 2
}
```

**Response** `200 OK` → `GroupScheduleSchema`

---

### `PUT /api/group-schedules/{schedule_id}/instructor` [INSTRUCTOR]
Редагування одного збереженого слоту розкладу групи.

**Path params:**
- `schedule_id`

**Request body:**
```json
{
  "date": "2024-09-03",
  "start_time": "10:00:00",
  "end_time": "12:00:00"
}
```

**Response** `200 OK` → `GroupScheduleSchema`

---

## 7. Practice Schedules — Розклад практичних занять

Аналогічний двоетапний процес для індивідуальних практичних занять студента.

---

### `POST /api/practice-schedules/generate` [ADMIN]
Генерація пропозиції практичного розкладу для студента (не зберігає в БД).

**Request body:**
```json
{
  "study_plan_id": 3,
  "start_date": "2024-10-01",
  "end_date": "2024-12-31",
  "schedules_per_day": 1,
  "include_weekends": false,
  "instructor_id": 2
}
```

**Response** `200 OK`:
```json
[
  {
    "date": "2024-10-01",
    "start_time": "10:00:00",
    "end_time": "12:00:00",
    "vehicle": {
      "id": 1,
      "brand": "Toyota",
      "model": "Corolla",
      "manufacture_year": 2020,
      "license_plate": "AA1234BB",
      "category_id": 2,
      "transmission_id": 1,
      "is_active": true
    },
    "instructor": { ... }
  }
]
```

---

### `POST /api/study-plans/{study_plan_id}/practice-schedule/parameters` [ADMIN]
Отримати доступні ресурси для нового практичного слоту (при генерації).

**Path params:**
- `study_plan_id`

**Request body:**
```json
{
  "date": "2024-10-02",
  "start_time": null,
  "vehicle_id": null,
  "instructor_id": null,
  "other_schedules": []
}
```

**Response** `200 OK`:
```json
{
  "start_times": ["08:00:00", "10:00:00"],
  "vehicles": [{ "id": 1, "brand": "Toyota", ... }],
  "instructors": [{ ... }]
}
```

---

### `POST /api/study-plans/{study_plan_id}/practice-schedule/confirm` [ADMIN]
Підтвердження та збереження практичного розкладу студента.

**Path params:**
- `study_plan_id`

**Request body** — масив слотів:
```json
[
  {
    "date": "2024-10-01",
    "start_time": "10:00:00",
    "end_time": "12:00:00",
    "instructor_id": 2,
    "vehicle_id": 1
  }
]
```

**Response** `201 Created` → `list[PracticeScheduleSchema]`:
```json
[
  {
    "id": 20,
    "student_id": 5,
    "date": "2024-10-01",
    "start_time": "10:00:00",
    "end_time": "12:00:00",
    "instructor_id": 2,
    "vehicle_id": 1
  }
]
```

---

### `POST /api/practice-schedules/{schedule_id}/parameters` [ADMIN, INSTRUCTOR]
Отримати доступні ресурси для редагування вже збереженого практичного слоту.

**Path params:**
- `schedule_id` — id існуючого практичного заняття

**Request body:**
```json
{
  "date": "2024-10-05",
  "start_time": null,
  "vehicle_id": null,
  "instructor_id": null,
  "other_schedules": null
}
```

**Response** `200 OK` → `FreePracticeScheduleParametersSchema` (div. вище)

---

### `PUT /api/practice-schedules/{schedule_id}/admin` [ADMIN]
Редагування одного збереженого слоту практичного заняття.

**Path params:**
- `schedule_id`

**Request body:**
```json
{
  "date": "2024-10-05",
  "start_time": "09:00:00",
  "end_time": "11:00:00",
  "instructor_id": 2,
  "vehicle_id": 1
}
```

**Response** `200 OK` → `PracticeScheduleSchema`

---

### `PUT /api/practice-schedules/{schedule_id}/instructor` [INSTRUCTOR]
Редагування одного збереженого слоту практичного заняття.

**Path params:**
- `schedule_id`

**Request body:**
```json
{
  "date": "2024-10-05",
  "start_time": "09:00:00",
  "end_time": "11:00:00"
}
```

**Response** `200 OK` → `PracticeScheduleSchema`

---

## 8. Schedule — Перегляд розкладу

### `POST /api/schedule/` [VERIFIED]
Отримання розкладу для певної сутності за обраний період.

**Request body:**
```json
{
  "view_type": "week",
  "start_date": "2024-10-07",
  "entity_type": "group",
  "entity_id": 1
}
```

| Поле | Тип | Можливі значення |
|------|-----|-----------------|
| `view_type` | string | `week` — тиждень від `start_date`; `month` — місяць |
| `entity_type` | string | `student`, `instructor`, `group`, `cabinet`, `vehicle` |
| `entity_id` | int | id відповідної сутності |

**Response** `200 OK` — змішаний список занять:

Для теоретичних занять (`schedule_type: "group"`):
```json
{
  "schedule_type": "group",
  "id": 10,
  "date": "2024-10-07",
  "start_time": "09:00:00",
  "end_time": "11:00:00",
  "instructor": { ... },
  "duration": "02:00:00",
  "is_editable": true,
  "cabinet": { "id": 1, "name": "Кабінет 101", "is_active": true },
  "group_name": "Група А-2024"
}
```

Для практичних занять (`schedule_type: "practice"`):
```json
{
  "schedule_type": "practice",
  "id": 20,
  "date": "2024-10-08",
  "start_time": "10:00:00",
  "end_time": "12:00:00",
  "instructor": { ... },
  "duration": "02:00:00",
  "is_editable": false,
  "vehicle": { ... },
  "student_initials": "Петренко І. О."
}
```

---

## 9. Categories — Категорії водійських прав

### `GET /api/categories/` [ADMIN]
Список категорій з пагінацією.

**Query params:**
| Параметр | Тип | Опис |
|----------|-----|------|
| `search` | string \| null | Пошук за назвою |
| `sort_order` | `asc` \| `desc` | `asc` |
| `page_size` | int | `10` |
| `page_number` | int | `1` |

**Response** `200 OK`:
```json
{
  "categories": [
    {
      "id": 1,
      "name": "B",
      "theory_lessons_amount": 20,
      "theory_lesson_duration": "02:00:00",
      "age_to_get": 18
    }
  ],
  "total_categories": 5
}
```

---

### `GET /api/categories/all` [ADMIN]
Список всіх категорій.

**Response** `200 OK`:
```json
[
    {
      "id": 1,
      "name": "B",
      "theory_lessons_amount": 20,
      "theory_lesson_duration": "02:00:00",
      "age_to_get": 18
    }
  ]
```

---

### `GET /api/categories/active` [ADMIN]
Список всіх активних категорій.

**Response** `200 OK`:
```json
[
    {
      "id": 1,
      "name": "B",
      "theory_lessons_amount": 20,
      "theory_lesson_duration": "02:00:00",
      "age_to_get": 18
    }
  ]
```

---

### `POST /api/categories/` [ADMIN]
Створення категорії.

**Request body:**
```json
{
  "name": "C",
  "theory_lessons_amount": 25,
  "theory_lesson_duration": "02:00:00",
  "age_to_get": 21
}
```

| Поле | Тип | Валідація |
|------|-----|-----------|
| `name` | string | 1–50 символів |
| `theory_lessons_amount` | int | 1–100, за замовч. 20 |
| `theory_lesson_duration` | time | 00:30–08:00, за замовч. 02:00 |
| `age_to_get` | int | 1–100, за замовч. 18 |

**Response** `201 Created` → `CategorySchema`

---

### `PUT /api/categories/{category_id}` [ADMIN]
Оновлення категорії.

**Response** `200 OK` → `CategorySchema`

---

## 10. Transmissions — Типи коробки передач

### `GET /api/transmissions/` [ADMIN]
Список типів КПП з пагінацією.

**Query params:** `search`, `sort_order`, `page_size`, `page_number`

**Response** `200 OK`:
```json
{
  "transmissions": [
    { "id": 1, "name": "Механіка" },
    { "id": 2, "name": "Автомат" }
  ],
  "total_transmissions": 2
}
```

---

### `GET /api/transmissions/all` [ADMIN]
Список всіх трансмісій.

**Response** `200 OK`:
```json
[
    { "id": 1, "name": "Механіка" },
    { "id": 2, "name": "Автомат" }
  ]
```

---

### `GET /api/transmissions/Active` [ADMIN]
Список всіх активних трансмісій.

**Response** `200 OK`:
```json
[
    { "id": 1, "name": "Механіка" },
    { "id": 2, "name": "Автомат" }
  ]
```

---

### `POST /api/transmissions/` [ADMIN]
Створення типу КПП.

**Request body:**
```json
{ "name": "Варіатор" }
```

**Response** `201 Created` → `TransmissionSchema`

---

### `PUT /api/transmissions/{transmission_id}` [ADMIN]
Оновлення типу КПП.

**Response** `200 OK` → `TransmissionSchema`

---

## 11. Category Transmissions — Комбінації категорія + КПП

### `GET /api/category-transmissions/` [ADMIN]
Список усіх активних/неактивних комбінацій з пагінацією.

**Query params:**
| Параметр | Тип | Опис |
|----------|-----|------|
| `search` | string \| null | Пошук за назвою |
| `is_active` | bool \| null | Фільтр за активністю |
| `sort_order` | `asc` \| `desc` | `asc` |
| `page_size` | int | `10` |
| `page_number` | int | `1` |

**Response** `200 OK`:
```json
{
  "category_transmissions": [
    {
      "category_id": 1,
      "transmission_id": 1,
      "category_transmission_name": "B Механіка",
      "theory_lessons_amount": 20,
      "theory_lesson_duration": "02:00:00",
      "age_to_get": 18,
      "practice_lessons_amount": 20,
      "practice_lesson_duration": "02:00:00",
      "is_active": true
    }
  ],
  "total_category_transmissions": 4
}
```

---

### `GET /api/category-transmissions/categories/{category_id}/transmissions/{transmission_id}` [ADMIN]
Деталі конкретної комбінації з описом.

**Response** `200 OK` → `CategoryTransmissionDetailsSchema` (включає поле `description`):
```json
{
  "category_id": 1,
  "transmission_id": 1,
  "category_transmission_name": "B Механіка",
  "theory_lessons_amount": 20,
  "theory_lesson_duration": "02:00:00",
  "age_to_get": 18,
  "practice_lessons_amount": 20,
  "practice_lesson_duration": "02:00:00",
  "is_active": true,
  "description": "Стандартний курс для категорії B з механічною КПП."
}
```

---

### `GET /api/category-transmissions/all` [ADMIN]
Усі комбінації.

**Response** `200 OK` → `CategoryTransmissionSchema`:
```json
[
{
  "category_id": 1,
  "transmission_id": 1,
  "practice_lessons_amount": 20,
  "practice_lesson_duration": "02:00:00",
  "is_active": true,
  "description": "Стандартний курс для категорії B з механічною КПП."
}
]
```

---

### `GET /api/category-transmissions/active` [ADMIN]
Усі активні комбінації.

**Response** `200 OK` → `CategoryTransmissionSchema`:
```json
[
{
  "category_id": 1,
  "transmission_id": 1,
  "practice_lessons_amount": 20,
  "practice_lesson_duration": "02:00:00",
  "is_active": true,
  "description": "Стандартний курс для категорії B з механічною КПП."
}
]
```

---

### `POST /api/category-transmissions/` [ADMIN]
Створення нової комбінації категорія + КПП.

**Request body:**
```json
{
  "category_id": 1,
  "transmission_id": 2,
  "practice_lessons_amount": 20,
  "practice_lesson_duration": "02:00:00",
  "description": "Курс для категорії B з автоматичною КПП."
}
```

**Response** `201 Created` → `CategoryTransmissionSchema`

---

### `PUT /api/category-transmissions/categories/{category_id}/transmissions/{transmission_id}` [ADMIN]
Оновлення комбінації (в т.ч. активація/деактивація).

**Request body:**
```json
{
  "practice_lessons_amount": 25,
  "practice_lesson_duration": "02:00:00",
  "description": "Оновлений опис курсу.",
  "is_active": false
}
```

**Response** `200 OK` → `CategoryTransmissionSchema`

---

## 12. Cabinets — Навчальні кабінети

### `GET /api/cabinets/` [ADMIN]
Список кабінетів з пагінацією.

**Query params:** `search`, `is_active` (bool\|null), `sort_order`, `page_size`, `page_number`

**Response** `200 OK`:
```json
{
  "cabinets": [
    { "id": 1, "name": "Кабінет 101", "is_active": true, "capacity": 20 }
  ],
  "total_cabinets": 5
}
```

---

### `GET /api/cabinets/all` [ADMIN]
Список кабінетів.

**Response** `200 OK`:
```json
[
    { "id": 1, "name": "Кабінет 101", "is_active": true, "capacity": 20 }
  ]
```

---

### `POST /api/cabinets/` [ADMIN]
Створення кабінету.

**Request body:**
```json
{ 
  "name": "Кабінет 202",
  "capacity": 20 
  }
```

> `is_active` встановлюється `true` автоматично.

**Response** `201 Created` → `CabinetSchema`

---

### `PUT /api/cabinets/{cabinet_id}` [ADMIN]
Оновлення кабінету (назва, активність, вмістимість).

**Request body:**
```json
{ "name": "Кабінет 202", "is_active": false, "capacity": 20 }
```

**Response** `200 OK` → `CabinetSchema`

---

## 13. Vehicles — Транспортні засоби

### `GET /api/vehicles/` [ADMIN]
Список ТЗ з пагінацією.

**Query params:**
| Параметр | Тип | Опис |
|----------|-----|------|
| `search` | string \| null | Пошук за маркою, моделлю, номером |
| `category_id` | int \| null | Фільтр за категорією |
| `transmission_id` | int \| null | Фільтр за типом КПП |
| `is_active` | bool \| null | Фільтр за активністю |
| `sort_by` | `brand` \| `model` \| `license_plate` | `license_plate` |
| `sort_order` | `asc` \| `desc` | `asc` |
| `page_size` | int | `10` |
| `page_number` | int | `1` |

**Response** `200 OK`:
```json
{
  "vehicles": [
    {
      "id": 1,
      "brand": "Toyota",
      "model": "Corolla",
      "manufacture_year": 2020,
      "license_plate": "AA1234BB",
      "category_id": 2,
      "transmission_id": 1,
      "is_active": true,
      "category_transmission_name": "B Механіка"
    }
  ],
  "total_vehicles": 10
}
```

---

### `GET /api/vehicles/all` [ADMIN]
Список ТЗ.

**Response** `200 OK`:
```json
[
    {
      "id": 1,
      "brand": "Toyota",
      "model": "Corolla",
      "manufacture_year": 2020,
      "license_plate": "AA1234BB",
      "category_id": 2,
      "transmission_id": 1,
      "is_active": true
    }
  ]
```

---

### `POST /api/vehicles/` [ADMIN]
Додавання транспортного засобу.

**Request body:**
```json
{
  "brand": "Volkswagen",
  "model": "Golf",
  "manufacture_year": 2021,
  "license_plate": "BB5678CC",
  "category_id": 2,
  "transmission_id": 2
}
```

| Поле | Тип | Валідація |
|------|-----|-----------|
| `manufacture_year` | int | 1970–3000 |
| `license_plate` | string | 1–20 символів |

**Response** `201 Created` → `VehicleSchema`

---

### `PUT /api/vehicles/{vehicle_id}` [ADMIN]
Оновлення ТЗ (в т.ч. активація/деактивація).

**Request body:**
```json
{
  "brand": "Volkswagen",
  "model": "Golf",
  "manufacture_year": 2021,
  "license_plate": "BB5678CC",
  "is_active": false
}
```

> При оновленні `category_id` та `transmission_id` не передаються — вони задаються при створенні.

**Response** `200 OK` → `VehicleSchema`

---

## 14. Testing — Тестування

### `POST /api/testing/upload` [ADMIN]
Завантаження бази тестових питань з архіву (`.zip`).

**Request:** `multipart/form-data`
- `file` — файл архіву

Очікувана структура JSON у файлі:
```json
{
  "tests": [
    {
      "question": { "uk": "Питання укр.", "en": "Question eng." },
      "options": [
        { "id": 1, "text": { "uk": "Варіант 1", "en": "Option 1" } },
        { "id": 2, "text": { "uk": "Варіант 2", "en": "Option 2" } }
      ],
      "answer_id": 1,
      "image_path": "images/q1.png"
    }
  ]
}
```

> `image_path` — відносний шлях до зображення у zip-архіві. Зберігається у `/static/`.

**Response** `200 OK` — результат завантаження

---

### `GET /api/testing/start` [VERIFIED]
Отримання набору випадкових питань для тесту (за замовчуванням 20 питань).

**Response** `200 OK`:
```json
[
  {
    "id": 42,
    "question_uk": "Що означає цей знак?",
    "question_en": "What does this sign mean?",
    "options": [
      { "id": 1, "text": { "uk": "Зупинка заборонена", "en": "No stopping" } },
      { "id": 2, "text": { "uk": "Стоянка заборонена", "en": "No parking" } },
      { "id": 3, "text": { "uk": "Обмеження швидкості", "en": "Speed limit" } }
    ],
    "answer_id": 1,
    "image_url": "http://localhost:8000/static/sign_01.png"
  }
]
```

> `image_url` — повний URL зображення або `null` якщо зображення немає.

---

## Коди помилок

| HTTP код | Значення |
|----------|----------|
| `400 Bad Request` | Невалідні дані запиту |
| `401 Unauthorized` | Відсутній або невалідний токен |
| `403 Forbidden` | Недостатньо прав |
| `404 Not Found` | Ресурс не знайдено |
| `409 Conflict` | Конфлікт (дублікат, порушення обмежень) |
| `422 Unprocessable Entity` | Помилка валідації Pydantic |
| `500 Internal Server Error` | Серверна помилка |

Формат відповіді з помилкою:
```json
{
  "detail": "Опис помилки"
}
```

---

## Потоки використання для frontend

### Реєстрація та вхід студента
```
POST /api/auth/register
  → отримати підтвердження email
POST /api/auth/verify-email/{token}
  → email підтверджений
POST /api/auth/login
  → зберегти access_token
```

### Подача заявки студентом
```
GET /api/users/students/me
  → перевірити поточні плани
POST /api/students/requests  { student_id, category_id, transmission_id }
  → заявка в статусі "pending"
GET /api/students/{student_id}/requests
  → стежити за статусом
```

### Обробка заявки адміністратором
```
GET /api/students/requests?request_status=pending
  → список заявок
PATCH /api/students/requests/{id}  { request_status: "accepted", group_id: 3 }
  → студент зарахований до групи, StudyPlan створено автоматично
```

### Генерація розкладу групи адміністратором
```
POST /api/group-schedules/generate  { group_id, start_date, end_date, ... }
  → отримати пропозицію слотів (не збережено)
  [редагувати окремі слоти через POST /api/groups/{id}/schedule/parameters]
POST /api/groups/{group_id}/schedule/confirm  [ ...slots ]
  → розклад збережений
```

### Перегляд розкладу
```
POST /api/schedule/  { view_type: "week", start_date, entity_type: "student", entity_id: 5 }
  → список занять (теорія + практика) за тиждень
```
