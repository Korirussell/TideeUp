# TideeUp - Campus Commerce Platform

A dual-purpose hyper-local platform for university students featuring:

1. **Sales Marketplace** — Buy/sell used items within your campus community with geographic proximity matching
2. **TideeUp Community** — Share items for free donation within your residential community, gamified with reputation leaderboards

## 🚀 Key Features

### Sales Marketplace
- Verified .edu email authentication
- Intelligent dorm-based sorting using geo-spatial algorithms
- Product listings with image upload
- Transaction management with state machine
- Buyer-seller messaging system

### TideeUp Community
- Free item donations within residential halls
- 48-hour expiration system for urgency
- Reputation scoring and gamification
- Real-time leaderboards (dorm-specific and campus-wide)
- Achievement badges and social recognition

## 🏗️ Architecture

Built with a microservices architecture using:
- **Backend**: FastAPI with PostgreSQL and Redis
- **Frontend**: React with Tailwind CSS
- **Database**: PostgreSQL with PostGIS for spatial queries
- **Caching**: Redis for performance optimization
- **Deployment**: Docker containers on AWS

## 📊 Technical Highlights

- **Geo-spatial Intelligence**: PostGIS spatial indexing for O(log n) distance queries
- **Event-driven Architecture**: Asynchronous communication between services
- **Real-time Features**: WebSocket-based leaderboard updates
- **Scalable Design**: Microservices with independent scaling capabilities
- **Security**: JWT authentication with .edu domain verification

## 🛠️ Quick Start

1. **Prerequisites**
   ```bash
   docker --version
   docker-compose --version
   ```

2. **Clone and Setup**
   ```bash
   git clone <repository-url>
   cd TideeUp
   ```

3. **Start Services**
   ```bash
   docker-compose up -d
   ```

4. **Access Application**
   - Frontend: http://localhost:3000
   - API Gateway: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## 📁 Project Structure

```
TideeUp/
├── backend/
│   ├── api_gateway/          # Single entry point for all requests
│   ├── auth_service/         # User authentication and .edu verification
│   ├── sales_service/        # Sales marketplace functionality
│   ├── geo_service/          # Geo-spatial distance calculations
│   ├── tideup_service/       # Free donation community features
│   ├── reputation_service/   # Points and gamification system
│   ├── order_service/        # Transaction state management
│   ├── messaging_service/    # Buyer-seller communication
│   ├── leaderboard_service/  # Real-time leaderboard rankings
│   └── shared/              # Common utilities and models
├── frontend/                # React SPA with dual-section UI
├── database/               # SQL schemas and migrations
├── docs/                   # Architecture and API documentation
└── docker-compose.yml      # Multi-service orchestration
```

## 🎯 Business Impact

- **Reduces shipping costs** for students through local transactions
- **Builds community** through gamified giving and reputation systems
- **Reduces waste** by encouraging item reuse within campus communities
- **Creates network effects** at the dorm level with leaderboard competition

## 🔧 Development

### Running Individual Services
```bash
# Start specific service
cd backend/auth_service
uvicorn main:app --reload --port 8001

# Start frontend
cd frontend
npm start
```

### Database Management
```bash
# Run migrations
docker-compose exec postgres psql -U tideup -d tideup_db -f /docker-entrypoint-initdb.d/init.sql

# Access database
docker-compose exec postgres psql -U tideup -d tideup_db
```

## 📈 Performance Metrics

- **Geo-spatial queries**: < 50ms p99 latency with Redis caching
- **Leaderboard updates**: Real-time with WebSocket connections
- **Concurrent users**: Designed for 1000+ simultaneous users
- **Database optimization**: Spatial indexing for O(log n) distance calculations

## 🚀 Deployment

The application is containerized and ready for deployment on:
- AWS EC2 with RDS PostgreSQL and ElastiCache Redis
- Google Cloud Platform
- Azure Container Instances
- Any Docker-compatible platform

## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

This is a portfolio project demonstrating full-stack development capabilities including:
- Microservices architecture design
- Geo-spatial data processing
- Real-time systems with WebSockets
- Gamification and user engagement
- Scalable database design with PostgreSQL and Redis

---

**Built with ❤️ for the campus community**
