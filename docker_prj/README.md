# 🐳 Docker CI/CD Demo Project

A demonstration of Docker containerization with CI/CD pipelines, health checks, and production-ready deployment configurations.

## 📋 Project Overview

This project demonstrates the assignment requirements:
- **GitHub Actions**: Automated CI/CD pipeline setup
- **Deployment Workflows**: Automated testing, building, and deployment
- **Health Checks**: Comprehensive health monitoring system
- **Production Ready Images**: Multi-stage builds with security best practices

## 🏗️ Architecture

```
┌─────────────────────────────────┐
│         Flask App               │
│    (Python API with            │
│     Health Checks)              │
│       Port 5000                 │
└─────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Docker (20.10+)
- Docker Compose (2.0+)
- Git

### 1. Clone the Repository
```bash
git clone <repository-url>
cd docker_prj
```

### 2. Make Deploy Script Executable
```bash
chmod +x deploy.sh
```

### 3. Start Production Environment
```bash
./deploy.sh start
```

## 🛠️ Available Commands

The `deploy.sh` script provides several commands:

```bash
# Production
./deploy.sh start        # Start production environment
./deploy.sh build        # Build Docker images
./deploy.sh test         # Run tests

# Management
./deploy.sh stop         # Stop all services
./deploy.sh clean        # Clean up containers and images
./deploy.sh logs         # Show application logs
./deploy.sh health       # Check application health
```

## 📊 Application Endpoints

Once running, the application provides several endpoints:

### Web Interface
- **Home Page**: http://localhost:5000

### API Endpoints
- **Health Check**: `GET /health`
- **Detailed Health**: `GET /health/detailed`
- **App Info**: `GET /api/info`
- **Metrics**: `GET /api/metrics`
- **Echo Service**: `POST /api/echo`

## 🧪 Testing

### Running Tests
```bash
# Using deploy script
./deploy.sh test
```

## 🐳 Docker Configuration

### Multi-Stage Dockerfile
The production Dockerfile uses multi-stage builds:
1. **Builder Stage**: Installs build dependencies and Python packages
2. **Production Stage**: Contains only runtime dependencies

### Security Features
- Non-root user execution
- Minimal base image (python:3.11-slim)
- Security labels and metadata
- Health checks built-in
- No secrets in images

### Docker Compose Environment
- **Production**: `docker-compose.yml` - Production-ready configuration

## 🔒 Security

### Implemented Security Measures
- ✅ Non-root container execution
- ✅ Multi-stage builds to reduce attack surface
- ✅ Dependency vulnerability scanning
- ✅ Container image scanning with Trivy

## 🔄 CI/CD Pipeline

The GitHub Actions pipeline includes:

### 1. Testing Stage
- Unit tests with coverage
- Code linting with flake8
- Security scanning with bandit and safety

### 2. Security Stage
- Dependency vulnerability scanning
- Static code analysis
- Container image scanning

### 3. Build Stage
- Multi-platform Docker builds (amd64, arm64)
- Image tagging and metadata
- Registry push to GitHub Container Registry

### 4. Deploy Stage
- Staging deployment (develop branch)
- Production deployment (releases)

## 📈 Health Checks

### Health Check System
- **Basic Health**: `/health` - Simple status check
- **Detailed Health**: `/health/detailed` - System metrics and status
- **Docker Health**: Built-in Docker health checks for container monitoring

### Logging
- Structured logging with timestamps
- Container log aggregation
- Application error handling and logging

## 🚀 Deployment

### Local Deployment
```bash
# Production
./deploy.sh start
```

### Environment Variables
```bash
# Application
ENVIRONMENT=production
FLASK_ENV=production
PORT=5000
```

## 🆘 Troubleshooting

### Common Issues

#### Port Already in Use
```bash
# Stop conflicting services
./deploy.sh stop
```

#### Health Check Failures
```bash
# Check application logs
./deploy.sh logs

# Check health endpoint manually
curl http://localhost:5000/health
```

### Getting Help
- Check the logs: `./deploy.sh logs`
- Verify health: `./deploy.sh health`
