# TideeUp Setup Guide

This guide will help you set up and run the TideeUp campus commerce platform on your local machine.

## Prerequisites

Before you begin, ensure you have the following installed:

- **Docker** (version 20.10 or higher)
- **Docker Compose** (version 2.0 or higher)
- **Git** (for cloning the repository)
- **Node.js** (version 18 or higher) - for local frontend development
- **Python** (version 3.11 or higher) - for local backend development

### Verify Installation

```bash
# Check Docker installation
docker --version
docker-compose --version

# Check Node.js installation
node --version
npm --version

# Check Python installation
python --version
```

## Quick Start (Docker)

The easiest way to run TideeUp is using Docker Compose, which will set up all services automatically.

### 1. Clone the Repository

```bash
git clone <repository-url>
cd TideeUp
```

### 2. Start All Services

```bash
# Start all services in the background
docker-compose up -d

# Or start with logs visible
docker-compose up
```

### 3. Wait for Services to Start

The first startup may take a few minutes as Docker downloads images and sets up the database. You can monitor the progress with:

```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs -f
```

### 4. Access the Application

Once all services are running, you can access:

- **Frontend**: http://localhost:3000
- **API Gateway**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Database**: localhost:5432 (username: tideup, password: tideup123)

### 5. Stop Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (clears database)
docker-compose down -v
```

## Development Setup

For active development, you may want to run services individually for better debugging and hot reloading.

### Backend Development

#### 1. Set Up Python Environment

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### 2. Set Up Database

```bash
# Start PostgreSQL and Redis
docker-compose up -d postgres redis

# Wait for database to be ready
docker-compose logs postgres

# Run database migrations (if any)
# This will be handled automatically by the init.sql script
```

#### 3. Run Individual Services

```bash
# Run API Gateway
cd api_gateway
uvicorn main:app --reload --port 8000

# Run Auth Service
cd auth_service
uvicorn main:app --reload --port 8001

# Run Sales Service
cd sales_service
uvicorn main:app --reload --port 8002

# Run Geo Service
cd geo_service
uvicorn main:app --reload --port 8003

# Run TideeUp Service
cd tideup_service
uvicorn main:app --reload --port 8004

# Run Reputation Service
cd reputation_service
uvicorn main:app --reload --port 8005

# Run Order Service
cd order_service
uvicorn main:app --reload --port 8006

# Run Messaging Service
cd messaging_service
uvicorn main:app --reload --port 8007

# Run Leaderboard Service
cd leaderboard_service
uvicorn main:app --reload --port 8008
```

### Frontend Development

#### 1. Set Up Node.js Environment

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

The frontend will be available at http://localhost:3000 with hot reloading enabled.

## Configuration

### Environment Variables

Create a `.env` file in the root directory for custom configuration:

```env
# Database Configuration
DATABASE_URL=postgresql://tideup:tideup123@localhost:5432/tideup_db
REDIS_URL=redis://localhost:6379

# JWT Configuration
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Service URLs (for API Gateway)
AUTH_SERVICE_URL=http://localhost:8001
SALES_SERVICE_URL=http://localhost:8002
GEO_SERVICE_URL=http://localhost:8003
TIDEUP_SERVICE_URL=http://localhost:8004
REPUTATION_SERVICE_URL=http://localhost:8005
ORDER_SERVICE_URL=http://localhost:8006
MESSAGING_SERVICE_URL=http://localhost:8007
LEADERBOARD_SERVICE_URL=http://localhost:8008

# Frontend Configuration
REACT_APP_API_URL=http://localhost:8000
```

### Database Configuration

The database is automatically initialized with sample data including:

- **Dorms**: 11 sample residential halls with coordinates
- **Users**: 5 sample users with different roles
- **Products**: 4 sample sales listings
- **TideeUp Items**: 4 sample donation items
- **Badges**: Sample achievement badges

## Testing

### Backend Testing

```bash
cd backend

# Run all tests
pytest

# Run specific service tests
pytest auth_service/tests/
pytest sales_service/tests/

# Run with coverage
pytest --cov=.
```

### Frontend Testing

```bash
cd frontend

# Run tests
npm test

# Run tests with coverage
npm run test:coverage

# Run linting
npm run lint

# Fix linting issues
npm run lint:fix
```

## API Documentation

Once the services are running, you can access the interactive API documentation:

- **API Gateway**: http://localhost:8000/docs
- **Individual Services**: 
  - Auth Service: http://localhost:8001/docs
  - Sales Service: http://localhost:8002/docs
  - Geo Service: http://localhost:8003/docs
  - TideeUp Service: http://localhost:8004/docs
  - Reputation Service: http://localhost:8005/docs
  - Order Service: http://localhost:8006/docs
  - Messaging Service: http://localhost:8007/docs
  - Leaderboard Service: http://localhost:8008/docs

## Troubleshooting

### Common Issues

#### 1. Port Already in Use

If you get a "port already in use" error:

```bash
# Find process using the port
lsof -i :8000  # On macOS/Linux
netstat -ano | findstr :8000  # On Windows

# Kill the process
kill -9 <PID>  # On macOS/Linux
taskkill /PID <PID> /F  # On Windows
```

#### 2. Database Connection Issues

```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# View database logs
docker-compose logs postgres

# Restart database
docker-compose restart postgres
```

#### 3. Frontend Build Issues

```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install

# Clear build cache
rm -rf build
npm run build
```

#### 4. Docker Issues

```bash
# Clean up Docker resources
docker system prune -a

# Rebuild images
docker-compose build --no-cache

# Reset everything
docker-compose down -v
docker-compose up --build
```

### Health Checks

Check if all services are healthy:

```bash
# Check all services
curl http://localhost:8000/health

# Check individual services
curl http://localhost:8001/health  # Auth Service
curl http://localhost:8002/health  # Sales Service
curl http://localhost:8003/health  # Geo Service
curl http://localhost:8004/health  # TideeUp Service
curl http://localhost:8005/health  # Reputation Service
curl http://localhost:8006/health  # Order Service
curl http://localhost:8007/health  # Messaging Service
curl http://localhost:8008/health  # Leaderboard Service
```

## Production Deployment

For production deployment, consider the following:

### 1. Environment Variables

Update all environment variables for production:
- Use strong, unique secret keys
- Use production database credentials
- Configure proper CORS origins
- Set up SSL/TLS certificates

### 2. Database

- Use a managed PostgreSQL service (AWS RDS, Google Cloud SQL)
- Set up database backups
- Configure connection pooling
- Enable SSL connections

### 3. Caching

- Use a managed Redis service (AWS ElastiCache, Google Cloud Memorystore)
- Configure Redis persistence
- Set up Redis clustering for high availability

### 4. Load Balancing

- Use a load balancer (AWS ALB, Google Cloud Load Balancer)
- Configure health checks
- Set up SSL termination
- Enable sticky sessions if needed

### 5. Monitoring

- Set up application monitoring (DataDog, New Relic)
- Configure log aggregation (ELK Stack, Splunk)
- Set up alerting for critical issues
- Monitor database performance

## Support

If you encounter issues not covered in this guide:

1. Check the [Architecture Documentation](ARCHITECTURE.md)
2. Review the API documentation at http://localhost:8000/docs
3. Check the service logs: `docker-compose logs <service-name>`
4. Create an issue in the project repository

## Contributing

To contribute to the project:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

For more information, see the [Contributing Guidelines](CONTRIBUTING.md).
