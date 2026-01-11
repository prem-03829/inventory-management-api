# Inventory Management API
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![Flask](https://img.shields.io/badge/flask-%23000.svg?style=for-the-badge&logo=flask&logoColor=white)
![MIT License](https://img.shields.io/badge/license-MIT-green?style=for-the-badge)

A Flask-based REST API for managing products, stock updates, and audit history with proper validation and PATCH semantics.

This project focuses on backend fundamentals such as RESTful design, input validation, controlled state mutation, and audit logging.

## Features

- Create, read, update, and delete products
- Update stock using PATCH semantics (increment/decrement)
- Prevents negative stock values
- Stock change audit history with reasons
- JSON file-based persistence
- ISO 8601 UTC timestamps
- Clean and predictable API responses

## Tech Stack

- Python
- Flask
- JSON (file storage)

## API Endpoints

### Products

| Method | Endpoint | Description | Success Code |
|------|--------|------------| --- |
| GET | `/products` | Get all products | `200 OK` |
| POST | `/products` | Create a new product | `201 Created` |
| PATCH | `/products/{id}` | Update product stock | `200 OK` |
| DELETE | `/products/{id}` | Delete a product | `200 OK` |

---

### Stock History

| Method | Endpoint | Description | Success Code | 
|------|--------|------------| --- | 
| GET | /stock-history | Get full stock history | 200 OK | 
| GET | /stock-history/{product_id} | Get stock history for a product | 200 OK |

---

## Example Requests

### Create Product

```json
{
  "name": "Mechanical Keyboard",
  "stock": 25
}
```

### Update Stock (PATCH)

```json
{
  "change": -3,
  "reason": "Sold items"
}
```

## Validation Rules

- Product names must be non-empty strings
- Stock values must be integers (booleans rejected)
- Stock cannot go below zero
- Zero stock changes are rejected
- Every stock update must include a reason
- Duplicate product names are not allowed

## Error Handling

The API returns standard HTTP error codes with a JSON body explaining the error:

**Sample Error (400 Bad Request):**
```json
{
  "success": False, 
  "error": "Change should not be 0"
}
```

## Audit Logging

Each successful stock update logs:
```
  id
  product_id
  previous_stock
  change
  current_stock
  reason
  timestamp (UTC, ISO 8601)
```
Logs are stored in `stock-history.json`.

### Example Log Entry

```json
{
  "id": 4,
  "product_id": 1,
  "previous_stock": 25,
  "change": -5,
  "current_stock": 20,
  "reason": "Sold items",
  "timestamp": "2026-01-06T16:45:00Z"
}
```

## Project Structure

```
inventory-management-api/
├── app.py
├── products.json
├── stock-history.json
├── requirements.txt
├── .gitignore
└── README.md
```

## How to Run

### Setup and Installation

**Clone the repository:**

```bash
git clone https://github.com/prem-03829/inventory-management-api
cd inventory-management-api
```

**Create a virtual environment:**

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

**Install dependencies:**

```bash
pip install -r requirements.txt
```

**Run the application:**
```bash
# Run the app
python app.py
```

## How to Use the API

This project exposes a REST API and does not include a frontend UI.

After starting the server, use an API client such as:
- Insomnia
- Postman
- curl

### Base URL:

```
http://localhost:5000
```
Send HTTP requests to the endpoints documented above using JSON request bodies where required.

All responses are returned in JSON format.


## Learning Outcome

This project demonstrates:
- REST API design
- Proper PATCH usage
- Input validation
- Backend control flow
- Audit logging
- File-based persistence

## Future Improvements

- **Database Migration:** Move from JSON file storage to SQLite or PostgreSQL for better concurrency.
- **Authentication:** Add JWT-based authentication to secure endpoints.
- **Search & Filters:** Add query parameters to `/products` to filter by stock level or name.
- **Frontend:** Build a React or Tailwind CSS dashboard to visualize the inventory.

## License

MIT License