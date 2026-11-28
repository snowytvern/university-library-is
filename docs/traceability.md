# Матрица трассировки требований

| Требование | Use Case | Модель данных | API Endpoint | Интерфейс (Frontend) |
|------------|----------|---------------|--------------|----------------------|
| FR-01: Поиск книг | UC-01 | `Book`, `Author` | `GET /api/books/?search=` | `App.jsx` (поле поиска) |
| FR-02: Карточка книги | UC-01 | `Book`, `BookCopy` | `GET /api/books/{id}/` | `App.jsx` (карточки) |
| FR-03: Бронирование | UC-01 | `Reservation` | `POST /api/reservations/` | Кнопка «Забронировать» |
| FR-04: Защита от дублей | UC-01 | `Reservation` | Логика в `views.py` | Обработка ошибок |
| FR-05: Подтверждение брони | UC-01 | `Reservation` | `POST /reservations/{id}/confirm/` | Панель библиотекаря (в разработке) |
| FR-06: Выдача | UC-02 | `Loan` | `POST /api/loans/issue/` | — |
| FR-07: Возврат | UC-02 | `Loan` | `POST /loans/{id}/return_book/` | — |
| FR-10: Просрочки | UC-04 | `Fine` | `GET /api/fines/` | — |
| FR-12: Роли | — | `User` | `GET /users/me/` | `AuthContext.jsx` |