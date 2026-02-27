# Bitespeed Identity Reconciliation Backend

A FastAPI-based service that identifies and links customer contacts across multiple purchases based on email and phone number. Perfect for e-commerce platforms that need to track customers across purchases with different contact information.

## Problem Statement

Customers often use different email addresses and phone numbers for multiple purchases. Bitespeed collects contact details from shoppers and intelligently links them together to create a unified customer profile.

 
## Tech Stack

- **Backend**: FastAPI + Uvicorn
- **Database**: PostgreSQL (Render)
- **ORM**: SQLAlchemy 2.0
- **Serialization**: Pydantic v2
- **Deployment**: Vercel (serverless with Mangum)
- **Language**: Python 3.10+

## Project Architecture

```
.
├── app/                          # Main application package
│   ├── __init__.py
│   ├── core/                    # Core configurations
│   │   ├── __init__.py
│   │   ├── config.py            # Settings management
│   │   └── database.py          # Database connection & session
│   ├── models/                  # Database models
│   │   ├── __init__.py
│   │   └── contact.py           # Contact SQLAlchemy model
│   ├── schemas/                 # Pydantic request/response schemas
│   │   ├── __init__.py
│   │   ├── request.py           # IdentifyRequest schema
│   │   └── response.py          # ContactResponse & IdentifyResponse schemas
│   ├── services/                # Business logic layer
│   │   ├── __init__.py
│   │   └── identity_service.py  # Core identity reconciliation logic
│   └── routes/                  # API endpoints
│       ├── __init__.py
│       └── identity.py          # /api/identify endpoint
├── api/                         # Vercel serverless
│   └── index.py                 # Mangum handler for Vercel
├── main.py                      # FastAPI app initialization
├── requirements.txt             # Python dependencies
├── vercel.json                  # Vercel configuration
├── .env                         # Environment variables (not in git)
├── .env.example                 # Environment variables template
├── .gitignore                   # Git ignore file  
└── README.md                    # This file
```

## Setup Instructions

### Prerequisites
- Python 3.10 or higher
- PostgreSQL database (local or cloud)
- pip (Python package manager)

### 1. Create PostgreSQL Database

**Option A: Local PostgreSQL**
```bash
# Create database
createdb bitespeed
```

**Option B: Render Cloud PostgreSQL** (Recommended for testing)
1. Go to [render.com](https://render.com)
2. Sign up (free account available)
3. Click **New +** → **PostgreSQL**
4. Fill in details:
   - Name: `bitespeed`
   - Database: `bitespeed`
   - Region: Choose closest to you
5. Click **Create Database**
6. Copy the **Internal Database URL** from Connections section

### 2. Clone/Download Project

```powershell
cd C:\Users\91830\Desktop\python-identity
# or your project directory
```

### 3. Create Virtual Environment (Optional but Recommended)

```powershell
# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

**Dependencies installed:**
- fastapi==0.115.0
- uvicorn[standard]==0.30.1
- sqlalchemy==2.0.36
- psycopg==3.2.13 (PostgreSQL adapter)
- python-dotenv==1.0.0
- pydantic==2.9.0
- mangum==0.17.0 (ASGI→WSGI adapter for Vercel)

### 5. Configure Environment Variables

1. Create `.env` file in project root:
   ```bash
   copy .env.example .env
   ```

2. Edit `.env` with your database URL:
   ```
   DATABASE_URL=postgresql://user:password@localhost:5432/bitespeed
   APP_ENV=development
   ```

   **Render PostgreSQL URL format:**
   ```
   DATABASE_URL=postgresql://bitespeed_user:password@dpg-xxx.postgres.render.com:5432/bitespeed_db
   ```

### 6. Run the Application

```bash
# Start development server
python main.py

# Server runs at: http://localhost:8000
```

**Or with uvicorn directly:**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

### POST `/api/identify`

Identify a customer and link their contacts.

**Request:**
```json
{
  "email": "mcfly@hillvalley.edu",
  "phoneNumber": "123456"
}
```

**Response:**
```json
{
  "contact": {
    "primaryContatctId": 1,
    "emails": ["lorraine@hillvalley.edu", "mcfly@hillvalley.edu"],
    "phoneNumbers": ["123456"],
    "secondaryContactIds": [23]
  }
}
```

**Note**: Both `email` and `phoneNumber` are optional, but at least one must be provided.

### GET `/health`

Health check endpoint.

**Response:**
```json
{
  "status": "ok"
}
```

### GET `/contacts`

Get all contacts (debugging endpoint).

**Response:**
```json
{
  "count": 2,
  "contacts": [
    {
      "id": 1,
      "email": "lorraine@hillvalley.edu",
      "phoneNumber": "123456",
      "linkedId": null,
      "linkPrecedence": "primary",
      "createdAt": "2023-04-01T00:00:00.374000",
      "updatedAt": "2023-04-01T00:00:00.374000"
    }
  ]
}
```

## How It Works

The `/identify` endpoint performs the following steps:

1. **Find all linked contacts** by email or phone number
2. **Identify the primary contact** (oldest one, or newly created)
3. **Check for new information** (new email or phone)
4. **Create secondary contact** if new information exists
5. **Consolidate and return** all linked contact details

## Testing the API

### Using curl:

```bash
# Test 1: Create new contact
curl -X POST http://localhost:8000/identify \
  -H "Content-Type: application/json" \
  -d '{"email": "lorraine@hillvalley.edu", "phoneNumber": "123456"}'

# Test 2: Link with same phone, new email
curl -X POST http://localhost:8000/identify \
  -H "Content-Type: application/json" \
  -d '{"email": "mcfly@hillvalley.edu", "phoneNumber": "123456"}'

# Test 3: Query with just phone
curl -X POST http://localhost:8000/identify \
  -H "Content-Type: application/json" \
  -d '{"phoneNumber": "123456"}'
```

### Using Python requests:

```python
import requests

url = "http://localhost:8000/identify"
data = {
    "email": "mcfly@hillvalley.edu",
    "phoneNumber": "123456"
}

response = requests.post(url, json=data)
print(response.json())
```

### Using Postman:

1. Create a new POST request
2. URL: `http://localhost:8000/identify`
3. Body (JSON):
   ```json
   {
     "email": "mcfly@hillvalley.edu",
     "phoneNumber": "123456"
   }
   ```

## Database Schema

```sql
CREATE TABLE contacts (
    id SERIAL PRIMARY KEY,
    phoneNumber VARCHAR,
    email VARCHAR,
    linkedId INTEGER REFERENCES contacts(id),
    linkPrecedence VARCHAR DEFAULT 'primary',
    createdAt TIMESTAMP DEFAULT NOW(),
    updatedAt TIMESTAMP DEFAULT NOW(),
    deletedAt TIMESTAMP NULL
);

CREATE INDEX idx_email ON contacts(email);
CREATE INDEX idx_phone ON contacts(phoneNumber);
CREATE INDEX idx_linkedId ON contacts(linkedId);
```

### Contact Model Fields

| Field | Type | Description |
|-------|------|-------------|
| id | Integer | Unique contact ID (Primary Key) |
| email | String | Customer email address |
| phoneNumber | String | Customer phone number |
| linkedId | Integer | ID of linked primary contact (FK to contacts.id) |
| linkPrecedence | String | "primary" or "secondary" |
| createdAt | DateTime | When contact was created |
| updatedAt | DateTime | When contact was last updated |
| deletedAt | DateTime | Soft delete timestamp (nullable) |

## Business Logic Examples

### Example 1: Creating New Contact

**Request:**
```json
{
  "email": "george@hillvalley.edu",
  "phoneNumber": "919191"
}
```

**Result:** New contact created as "primary"

```
id: 1, email: george@hillvalley.edu, phone: 919191, linkPrecedence: primary
```

### Example 2: Linking Contacts with Shared Phone

**Existing:**
```
id: 1, email: lorraine@hillvalley.edu, phone: 123456, primary
```

**Request:**
```json
{
  "email": "mcfly@hillvalley.edu",
  "phoneNumber": "123456"
}
```

**Result:** New secondary contact created and linked
```
id: 1, email: lorraine@hillvalley.edu, phone: 123456, primary
id: 23, email: mcfly@hillvalley.edu, phone: 123456, secondary, linkedId: 1
```

**Response:**
```json
{
  "contact": {
    "primaryContatctId": 1,
    "emails": ["lorraine@hillvalley.edu", "mcfly@hillvalley.edu"],
    "phoneNumbers": ["123456"],
    "secondaryContactIds": [23]
  }
}
```

### Example 3: Consolidating Multiple Primaries

**Existing:**
```
id: 11, email: george@hillvalley.edu, phone: 919191, primary
id: 27, email: biffsucks@hillvalley.edu, phone: 717171, primary
```

**Request:**
```json
{
  "email": "george@hillvalley.edu",
  "phoneNumber": "717171"
}
```

**Result:** Contact 27 becomes secondary to Contact 11
```
id: 11, email: george@hillvalley.edu, phone: 919191, primary
id: 27, email: biffsucks@hillvalley.edu, phone: 717171, secondary, linkedId: 11
```

**Response:**
```json
{
  "contact": {
    "primaryContatctId": 11,
    "emails": ["george@hillvalley.edu", "biffsucks@hillvalley.edu"],
    "phoneNumbers": ["919191", "717171"],
    "secondaryContactIds": [27]
  }
}
```

## Service Architecture

### IdentityService (app/services/identity_service.py)

Core business logic with static methods:

- **reconcile()** - Main function to identify and link contacts
- **get_linked_contacts()** - Find all contacts linked by email/phone
- **find_primary()** - Identify the primary contact
- **consolidate_primaries()** - Merge multiple primary contacts
- **create_new_contact()** - Create new contact record
- **get_all_linked_for_primary()** - Retrieve all linked contacts
- **build_response()** - Format response data

## Error Handling

The API returns HTTP 500 for any exceptions:

```json
{
  "detail": "Error message describing what went wrong"
}
```

Common issues:
- Invalid DATABASE_URL environment variable
- Database connection failures
- Invalid request payload (both email and phone missing)

## Deployment

### Local Development

```bash
python main.py
```

### Vercel Production

The project is configured for Vercel serverless deployment:

1. Push code to GitHub
2. Connect repository to Vercel
3. Set environment variable `DATABASE_URL` in Vercel settings
4. Vercel auto-deploys on push

**Vercel Configuration** (vercel.json):
```json
{
  "buildCommand": "pip install -r requirements.txt",
  "outputDirectory": ".",
  "functions": {
    "api/index.py": {
      "runtime": "python3.11"
    }
  }
}
```

## Development Tips

### Debug Mode

Add logging to see query details:

```python
# In app/core/database.py
engine = create_engine(
    settings.DATABASE_URL,
    echo=True,  # Enable SQL logging
    ...
)
```

### Database Inspection

Use [Render Console](https://dashboard.render.com) or local psql:

```bash
# Connect to database
psql -U bitespeed_user -h dpg-xxx.postgres.render.com -d bitespeed_db

# List all contacts
SELECT * FROM contacts;

# See linked relationships
SELECT id, email, phoneNumber, linkedId, linkPrecedence FROM contacts;
```

### Test with Python

```python
import requests

# Test the API
response = requests.post(
    "http://localhost:8000/api/identify",
    json={"email": "test@example.com", "phoneNumber": "1234567890"}
)
print(response.json())
```

## Performance Considerations

- Database indexes on `email`, `phoneNumber`, and `linkedId` for fast lookups
- Connection pooling configured (pool_size=2, max_overflow=0)
- Recursive traversal optimized with visited set to avoid cycles

## Known Limitations

- Soft delete (deletedAt) not yet implemented in queries
- No pagination for large contact networks
- Single endpoint design (no CRUD operations on contacts)

## Future Enhancements

- [ ] Batch identify endpoint for multiple contacts
- [ ] Contact update/delete operations
- [ ] Advanced search and filtering
- [ ] Webhook notifications on contact linking
- [ ] Rate limiting and API key authentication
- [ ] Comprehensive logging and monitoring

## Troubleshooting

### Connection refused error
```
ConnectionRefusedError: [Errno 111] Connection refused
```
**Solution:** Ensure PostgreSQL is running and DATABASE_URL is correct in .env

### ImportError: Cannot import name
```
ModuleNotFoundError: No module named 'app'
```
**Solution:** Run application from project root directory

### 500 Internal Server Error
- Check .env file is set up correctly
- Review server logs for detailed error message
- Verify database credentials

## Contributing

To extend this project:

1. Add new models in `app/models/`
2. Create services in `app/services/`
3. Define schemas in `app/schemas/`
4. Add routes in `app/routes/`
5. Run tests before committing

## License

Open source - feel free to use and modify

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review examples above
3. Check server logs with `python main.py`

    createdAt TIMESTAMP DEFAULT NOW(),
    updatedAt TIMESTAMP DEFAULT NOW(),
    deletedAt TIMESTAMP
);

CREATE INDEX idx_email ON contacts(email);
CREATE INDEX idx_phone ON contacts(phoneNumber);
CREATE INDEX idx_linkedId ON contacts(linkedId);
```

## Key Features

✅ **Automatic identity linking** - Links contacts by email or phone  
✅ **Primary contact identification** - Oldest contact becomes primary  
✅ **Secondary contact creation** - New contact details are added as secondary  
✅ **Transitive linking** - Automatically links through intermediaries  
✅ **Primary reassignment** - Handles merging of multiple primary contacts  
✅ **Async-ready** - Built with FastAPI for high performance  

## Troubleshooting

### Database Connection Error
- Check `.env` file has correct `DATABASE_URL`
- Verify Render database is running
- Try using the **External Database URL** instead of Internal if on different network

### Port Already in Use
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9  # Mac/Linux
netstat -ano | findstr :8000   # Windows (then taskkill)
```

### Module Not Found
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```
 