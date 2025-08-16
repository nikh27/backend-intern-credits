# Credit Management API

A FastAPI-based backend for managing user credits, with daily credit addition and schema update functionality.

## Features

- Get user credits
- Add credits to a user
- Deduct credits from a user
- Reset user credits to zero
- Update database schema via API
- Daily automatic credit addition using APScheduler

## Tech Stack

- FastAPI
- SQLAlchemy
- MySQL
- APScheduler
- Pydantic

## Setup

1. **Clone the repository**

2. **Install dependencies**
   ```sh
   pip install -r requirements.txt
   ```

3. **Configure MySQL**
   - Ensure MySQL is running.
   - Create the database using [schema.sql](schema.sql):
     ```sh
     mysql -u root < schema.sql
     ```

4. **Run the API**
   ```sh
   uvicorn src.main:app --reload
   ```

## API Endpoints

- `GET /api/credits/{user_id}`  
  Get credits for a user.

- `POST /api/credits/{user_id}/add`  
  Add credits to a user.  
  **Body:** `{ "amount": int }`

- `POST /api/credits/{user_id}/deduct`  
  Deduct credits from a user.  
  **Body:** `{ "amount": int }`

- `PATCH /api/credits/{user_id}/reset`  
  Reset user credits to zero.

- `POST /api/schema/update`  
  Update database schema.  
  **Body:** `{ "sql": "SQL_STATEMENT" }`

## Scheduler

Credits are automatically incremented by 5 for all users daily at midnight UTC.