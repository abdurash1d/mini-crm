# Mini CRM - Lead Distribution System

A simple CRM system that distributes leads among operators based on configurable weights and load limits.

## Overview

This system manages the distribution of leads (customers) among operators through different sources (bots/channels). The distribution uses weighted random selection to ensure operators receive leads proportional to their configured weights, while respecting load limits.

## Architecture

### Data Model

- **Operator**: Represents a customer service operator
  - `is_active`: Whether the operator can receive new leads
  - `max_load`: Maximum number of active contacts

- **Lead**: Represents a customer/client
  - `external_id`: Unique identifier from external systems (phone, email, etc.)

- **Source**: Represents a communication channel (bot, social media, etc.)
  - Can have multiple operators assigned with different weights

- **Contact**: Represents a specific interaction
  - Links lead, source, and assigned operator
  - Contains the message and timestamp

- **SourceOperatorWeight**: Configuration for distribution
  - Defines which operators serve which sources
  - Sets the weight (priority) for each operator per source

### Distribution Logic

1. **Lead Identification**: Find existing lead by `external_id` or create new one
2. **Operator Filtering**:
   - Only active operators assigned to the source
   - Operators who haven't reached their `max_load` limit
3. **Weighted Selection**: Random selection based on weights
   - If operator is selected but at limit, try another
   - If no operators available, contact is created without assignment

## Installation

### Local Development

```bash
# Clone repository
git clone <repository-url>
cd crm-mini

# Install dependencies
pip install -r requirements.txt

# Run the application
uvicorn main:app --reload
```

### Docker

```bash
# Build and run with Docker Compose
docker-compose up --build
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Operators

- `GET /api/operators/` - List all operators
- `GET /api/operators/{id}` - Get operator by ID
- `POST /api/operators/` - Create new operator
- `PUT /api/operators/{id}` - Update operator

### Sources

- `GET /api/sources/` - List all sources with operator weights
- `GET /api/sources/{id}` - Get source by ID
- `POST /api/sources/` - Create new source with operator weights
- `PUT /api/sources/{id}/weights` - Update operator weights for source

### Contacts

- `GET /api/contacts/` - List all contacts
- `GET /api/contacts/{id}` - Get contact by ID
- `POST /api/contacts/` - **Create new contact (main distribution endpoint)**

### Leads

- `GET /api/leads/` - List all leads with their contacts
- `GET /api/leads/{id}` - Get lead by ID
- `GET /api/leads/by-external-id/{external_id}` - Get lead by external ID

## Usage Examples

### 1. Create Operators

```bash
curl -X POST "http://localhost:8000/api/operators/" \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice", "max_load": 10}'
```

### 2. Create Source with Weights

```bash
curl -X POST "http://localhost:8000/api/sources/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Telegram Bot",
    "operator_weights": [
      {"operator_id": 1, "weight": 30},
      {"operator_id": 2, "weight": 20}
    ]
  }'
```

### 3. Register Contact (Main Distribution)

```bash
curl -X POST "http://localhost:8000/api/contacts/" \
  -H "Content-Type: application/json" \
  -d '{
    "lead_external_id": "user123",
    "source_id": 1,
    "message": "Hello, I need help"
  }'
```

Response includes the assigned operator (if any):

```json
{
  "id": 1,
  "lead_id": 1,
  "source_id": 1,
  "operator_id": 1,
  "message": "Hello, I need help",
  "created_at": "2025-11-29T10:00:00Z"
}
```

## Distribution Algorithm

### Load Calculation
Current load = number of contacts assigned to operator (no status-based filtering implemented)

### Weight-based Selection
- Uses Python's `random.choices()` with weights
- Example: Operator A (weight 30) and Operator B (weight 20)
  - A gets ~60% of contacts, B gets ~40%
  - Actual distribution may vary due to randomness

### Fallback Behavior
If no suitable operators available:
- Contact is still created
- `operator_id` remains `null`
- No error returned (graceful degradation)

## Database

- **Engine**: SQLite (file-based for simplicity)
- **ORM**: SQLAlchemy 2.0
- **Migrations**: Alembic (manual setup due to compatibility issues)

## Testing

Run tests with pytest:

```bash
pytest tests/
```

### Test Coverage

- Distribution service logic
- Operator availability filtering
- Weighted random selection
- Load limit enforcement

## Development

### Project Structure

```
crm-mini/
├── app/
│   ├── database/          # Database connection and config
│   ├── models/           # SQLAlchemy models
│   ├── schemas/          # Pydantic schemas
│   ├── services/         # Business logic
│   └── routers/          # API endpoints
├── tests/               # Unit tests
├── alembic/            # Database migrations
├── main.py            # FastAPI application
├── requirements.txt   # Dependencies
├── Dockerfile        # Docker configuration
└── docker-compose.yml # Docker Compose setup
```

### Key Design Decisions

1. **External ID for Leads**: Allows integration with existing systems
2. **Flexible Weight Assignment**: Many-to-many relationship between sources and operators
3. **Graceful Degradation**: System continues working even without available operators
4. **Simple Load Calculation**: Count-based (can be extended with status-based logic)
5. **SQLite Choice**: Easy deployment, no additional services required

## Future Improvements

- Add contact status (active/closed) for better load calculation
- Implement deterministic distribution algorithms
- Add metrics and monitoring endpoints
- Implement authentication and authorization
- Add more comprehensive logging
- Support for PostgreSQL/MySQL in production
