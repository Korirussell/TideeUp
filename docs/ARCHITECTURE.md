# TideeUp Architecture Documentation

## Overview

TideeUp is a microservices-based campus commerce platform built with FastAPI, React, PostgreSQL, and Redis. The architecture follows modern microservices patterns with clear separation of concerns, scalability, and maintainability in mind.

## System Architecture

### High-Level Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React SPA     │    │   API Gateway   │    │  Microservices  │
│   (Frontend)    │◄──►│   (Port 8000)   │◄──►│   (Ports 8001+) │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Static Files  │    │   Load Balancer │    │   PostgreSQL    │
│   (Nginx)       │    │   (Optional)    │    │   (Port 5432)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                       │
                                                       ▼
                                              ┌─────────────────┐
                                              │     Redis       │
                                              │   (Port 6379)   │
                                              └─────────────────┘
```

## Microservices Architecture

### Service Breakdown

| Service | Port | Purpose | Dependencies |
|---------|------|---------|--------------|
| **API Gateway** | 8000 | Single entry point, request routing | All services |
| **Auth Service** | 8001 | User authentication, .edu verification | PostgreSQL |
| **Sales Service** | 8002 | Sales marketplace functionality | PostgreSQL |
| **Geo Service** | 8003 | Geo-spatial distance calculations | PostgreSQL |
| **TideeUp Service** | 8004 | Free donation community features | PostgreSQL |
| **Reputation Service** | 8005 | Points calculation, gamification | PostgreSQL |
| **Order Service** | 8006 | Transaction state management | PostgreSQL |
| **Messaging Service** | 8007 | Buyer-seller communication | PostgreSQL |
| **Leaderboard Service** | 8008 | Real-time leaderboard rankings | PostgreSQL, Redis |

### Service Communication

#### Synchronous Communication
- **HTTP/REST**: All inter-service communication uses HTTP REST APIs
- **API Gateway**: Routes requests to appropriate microservices
- **Service Discovery**: Services communicate via Docker network names

#### Asynchronous Communication
- **Redis Pub/Sub**: Real-time leaderboard updates
- **WebSocket**: Live leaderboard updates to frontend
- **Event-Driven**: Reputation events trigger leaderboard updates

## Database Architecture

### PostgreSQL Schema

#### Core Tables
- **users**: User accounts with .edu verification
- **dorms**: Residential halls with geo-coordinates
- **sales_products**: Marketplace listings
- **tideup_items**: Free donation items with 48h expiration
- **sales_orders**: Transaction state management
- **reputation_events**: Points calculation history
- **user_badges**: Achievement system
- **messages**: Buyer-seller communication
- **leaderboard_cache**: Cached rankings for performance

#### Key Relationships
```
users (1) ──► (N) sales_products
users (1) ──► (N) tideup_items
users (1) ──► (N) reputation_events
users (1) ──► (N) user_badges
dorms (1) ──► (N) users
dorms (1) ──► (N) sales_products
dorms (1) ──► (N) tideup_items
```

### Redis Usage
- **Caching**: Frequently accessed data (geo-queries, leaderboards)
- **Session Storage**: User sessions and temporary data
- **Pub/Sub**: Real-time notifications and updates

## Frontend Architecture

### React Application Structure

```
src/
├── components/          # Reusable UI components
│   ├── ui/             # Base UI components (Button, Card, etc.)
│   ├── Layout.tsx      # Main application layout
│   └── ProtectedRoute.tsx
├── contexts/           # React contexts for state management
│   ├── AuthContext.tsx
│   └── ThemeContext.tsx
├── pages/              # Page components
│   ├── Home.tsx
│   ├── Login.tsx
│   ├── Register.tsx
│   ├── Dashboard.tsx
│   ├── Sales.tsx
│   ├── TideeUp.tsx
│   ├── Leaderboard.tsx
│   └── Profile.tsx
├── lib/                # Utility functions
└── App.tsx             # Main application component
```

### State Management
- **React Query**: Server state management and caching
- **React Context**: Global application state (auth, theme)
- **React Hook Form**: Form state management
- **Local State**: Component-level state with useState/useReducer

## Security Architecture

### Authentication & Authorization
- **JWT Tokens**: Stateless authentication
- **.edu Email Verification**: Domain-based user validation
- **Role-Based Access**: User roles (buyer, seller, donor, receiver)
- **Password Hashing**: bcrypt for secure password storage

### Data Protection
- **Input Validation**: Pydantic models for request validation
- **SQL Injection Prevention**: SQLAlchemy ORM with parameterized queries
- **CORS Configuration**: Restricted cross-origin requests
- **Rate Limiting**: API rate limiting (implemented in gateway)

## Scalability Considerations

### Horizontal Scaling
- **Stateless Services**: All services are stateless and can be scaled horizontally
- **Database Connection Pooling**: Efficient database connection management
- **Load Balancing**: API Gateway can be load balanced
- **Container Orchestration**: Docker Compose for local, Kubernetes for production

### Performance Optimization
- **Database Indexing**: Optimized indexes for common queries
- **Redis Caching**: Frequently accessed data cached in Redis
- **Connection Pooling**: Database connection pooling
- **Lazy Loading**: Frontend lazy loading for better performance

### Monitoring & Observability
- **Health Checks**: Each service exposes health check endpoints
- **Logging**: Structured logging across all services
- **Metrics**: Performance metrics collection (planned)
- **Error Tracking**: Centralized error tracking (planned)

## Deployment Architecture

### Development Environment
- **Docker Compose**: Local development with all services
- **Hot Reloading**: Frontend and backend hot reloading
- **Database Seeding**: Sample data for development

### Production Environment
- **Container Orchestration**: Kubernetes or Docker Swarm
- **Database**: Managed PostgreSQL (AWS RDS, Google Cloud SQL)
- **Caching**: Managed Redis (AWS ElastiCache, Google Cloud Memorystore)
- **CDN**: Static asset delivery via CDN
- **Load Balancer**: Application load balancer
- **SSL/TLS**: HTTPS termination at load balancer

## Data Flow

### User Registration Flow
1. User submits registration form
2. Frontend sends request to API Gateway
3. API Gateway routes to Auth Service
4. Auth Service validates .edu email
5. Password hashed and user created
6. JWT token returned to frontend
7. User redirected to dashboard

### Sales Transaction Flow
1. User creates product listing
2. Sales Service stores listing in database
3. Geo Service calculates distances
4. Buyer views listings sorted by distance
5. Buyer creates order
6. Order Service manages transaction state
7. Messaging Service enables communication
8. Transaction completed

### TideeUp Donation Flow
1. User donates item
2. TideeUp Service creates item with 48h expiration
3. Reputation Service awards points
4. Leaderboard Service updates rankings
5. Real-time updates via WebSocket
6. Item claimed or expired

## Technology Stack

### Backend
- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: Python ORM
- **PostgreSQL**: Primary database
- **Redis**: Caching and real-time features
- **Pydantic**: Data validation
- **JWT**: Authentication tokens
- **WebSocket**: Real-time communication

### Frontend
- **React 18**: Modern React with hooks
- **TypeScript**: Type-safe JavaScript
- **Tailwind CSS**: Utility-first CSS framework
- **React Query**: Server state management
- **React Router**: Client-side routing
- **Axios**: HTTP client
- **React Hook Form**: Form management

### DevOps
- **Docker**: Containerization
- **Docker Compose**: Local orchestration
- **Nginx**: Reverse proxy and static file serving
- **Git**: Version control
- **GitHub Actions**: CI/CD (planned)

## Future Enhancements

### Planned Features
- **Mobile App**: React Native mobile application
- **Push Notifications**: Real-time mobile notifications
- **Advanced Analytics**: User behavior analytics
- **Machine Learning**: Recommendation engine
- **Payment Integration**: Stripe/PayPal integration
- **Image Processing**: Automatic image optimization
- **Search Engine**: Elasticsearch integration
- **Message Queues**: RabbitMQ for async processing

### Scalability Improvements
- **Service Mesh**: Istio for service communication
- **Event Sourcing**: Event-driven architecture
- **CQRS**: Command Query Responsibility Segregation
- **Database Sharding**: Horizontal database scaling
- **CDN Integration**: Global content delivery
- **Auto-scaling**: Kubernetes HPA
- **Circuit Breakers**: Fault tolerance patterns

## Conclusion

TideeUp's architecture is designed for scalability, maintainability, and performance. The microservices approach allows for independent scaling and deployment of individual services, while the modern technology stack ensures a great developer and user experience. The system is built with future growth in mind and can easily accommodate new features and increased load.
