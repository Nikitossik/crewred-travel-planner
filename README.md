# Travel Planner API

A FastAPI-based travel planning application that helps users manage travel projects and places to visit using the Art Institute of Chicago API.

## Features

- Create travel projects with name, description, and start date
- Add multiple places from Art Institute of Chicago API to projects (max 10 per project)
- Mark places as visited and add notes
- Automatically mark projects as completed when all places are visited
- Validate places exist in external API before adding
- Prevent deletion of projects with visited places
- Paginated project listings

## Project Structure

```
travel-planner-test/
├── app/
│   ├── models/         # SQLAlchemy models
│   ├── repositories/   # Data access layer
│   ├── services/       # Business logic
│   ├── routes/         # API endpoints
│   ├── schemas/        # Pydantic schemas
│   └── main.py         # FastAPI application
├── .env.example        # Environment variables template
├── requirements.txt    # Python dependencies
├── Dockerfile         # Docker configuration
└── README.md          # This file
```

## Installation & Setup

### Local Development

1. Clone the repository and navigate to project directory

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create environment file:
```bash
# Copy the example file and rename it
cp .env.example .env
```

4. Run the application:
```bash
uvicorn app.main:app --reload
```

The API will be available at http://localhost:8000

### Docker Setup

1. Build the Docker image:
```bash
docker build -t travel-planner .
```

2. Run the container:
```bash
docker run -p 8000:8000 travel-planner
```

The API will be available at http://localhost:8000
Database will be created automatically inside the container.

## API Endpoints

### Projects
- `GET /travel-project/` - List all projects with pagination
- `POST /travel-project/` - Create project (optionally with places)
- `GET /travel-project/{id}` - Get project by ID
- `PUT /travel-project/{id}` - Update project
- `DELETE /travel-project/{id}` - Delete project (only if no visited places)

### Places
- `GET /travel-project/{id}/places` - Get all places in project
- `POST /travel-project/{id}/places` - Add multiple places to project
- `GET /travel-project/{id}/places/{place_id}` - Get specific place
- `PUT /travel-project/{id}/places/{place_id}` - Update place (notes, visited status)

## External API Integration

Uses Art Institute of Chicago API: https://api.artic.edu/api/v1/places
- No authentication required
- Rate limit: 60 requests/minute
- Validates place existence before adding to projects

## Example Usage

### 1. Get projects with pagination:
```bash
GET /travel-project/?page=1&pageSize=10
```

Response:
```json
{
  "page": 1,
  "page_size": 10,
  "total": 25,
  "items": [
    {
      "id": 1,
      "name": "Chicago Art Tour",
      "description": "Visit art locations",
      "start_date": "2026-06-01",
      "completed": false
    }
  ]
}
```

### 2. Create project with multiple places:
```json
POST /travel-project/
{
  "name": "Chicago Art Tour",
  "description": "Visit art locations",
  "start_date": "2026-06-01",
  "place_ids": [33519, 33508, 12345]
}
```

### 3. Add multiple places to existing project:
```json
POST /travel-project/1/places
{
  "place_ids": [33520, 33521, 33522]
}
```

### 4. Mark place as visited:
```json
PUT /travel-project/1/places/1
{
  "visited": true,
  "notes": "Beautiful location with amazing architecture!"
}
```

### 5. Get all places in project:
```bash
GET /travel-project/1/places
```

Response:
```json
[
  {
    "id": 1,
    "external_id": 33519,
    "notes": "Beautiful location with amazing architecture!",
    "visited": true
  },
  {
    "id": 2,
    "external_id": 33508,
    "notes": null,
    "visited": false
  }
]
```

## Environment Variables

Configure the following variables in your `.env` file:

```
SQLALCHEMY_DATABASE_URL="sqlite:///data.db"
EXTERNAL_API_BASE_URL="https://api.artic.edu"
```

## Interactive Documentation

Visit http://localhost:8000/docs for Swagger UI interactive API documentation.

Alternative documentation is available at http://localhost:8000/redoc