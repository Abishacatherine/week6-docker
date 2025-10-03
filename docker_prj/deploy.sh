#!/bin/bash

# Docker CI/CD Demo Deployment Script
# This script provides easy deployment options for different environments

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default values
ENVIRONMENT="development"
BUILD_ARGS=""
COMPOSE_FILE="docker-compose.yml"

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to show usage
show_usage() {
    echo "Usage: $0 [OPTIONS] COMMAND"
    echo ""
    echo "Commands:"
    echo "  start       Start production environment"
    echo "  build       Build Docker images"
    echo "  test        Run tests"
    echo "  stop        Stop all services"
    echo "  clean       Clean up containers and images"
    echo "  logs        Show application logs"
    echo "  health      Check application health"
    echo ""
    echo "Options:"
    echo "  -h, --help     Show this help message"
    echo "  -v, --verbose  Enable verbose output"
    echo ""
    echo "Examples:"
    echo "  $0 start       # Start production environment"
    echo "  $0 test        # Run all tests"
}

# Function to check prerequisites
check_prerequisites() {
    print_status "Checking prerequisites..."
    
    # Check if Docker is installed
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    # Check if Docker Compose is installed
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    # Check if Docker daemon is running
    if ! docker info &> /dev/null; then
        print_error "Docker daemon is not running. Please start Docker first."
        exit 1
    fi
    
    print_success "All prerequisites are met"
}

# Function to build images
build_images() {
    print_status "Building Docker images..."

    export BUILD_DATE=$(date -u +'%Y-%m-%dT%H:%M:%SZ')
    export VERSION=${VERSION:-1.0.0}
    export VCS_REF=$(git rev-parse HEAD 2>/dev/null || echo "unknown")

    docker-compose -f docker-compose.yml build

    print_success "Images built successfully"
}

# Function to start production environment
start_app() {
    print_status "Starting production environment..."
    ENVIRONMENT="production"

    # Build and start all services
    docker-compose -f docker-compose.yml up -d --build

    print_success "Production environment started"
    print_status "Application available at: http://localhost:5000"
}

# Function to run tests
run_tests() {
    print_status "Running tests..."

    # Build and run tests in container
    docker build -t docker-cicd-demo:test .
    docker run --rm docker-cicd-demo:test python -m pytest test_app.py -v

    print_success "Tests completed"
}

# Function to stop services
stop_services() {
    print_status "Stopping services..."

    docker-compose -f docker-compose.yml down

    print_success "Services stopped"
}

# Function to clean up
cleanup() {
    print_status "Cleaning up containers and images..."

    # Stop and remove containers
    docker-compose -f docker-compose.yml down --remove-orphans

    # Remove unused images
    docker image prune -f

    # Remove unused volumes
    docker volume prune -f

    print_success "Cleanup completed"
}

# Function to show logs
show_logs() {
    print_status "Showing application logs..."

    if docker-compose -f docker-compose.yml ps | grep -q "Up"; then
        docker-compose -f docker-compose.yml logs -f app
    else
        print_error "No running services found"
        exit 1
    fi
}

# Function to check health
check_health() {
    print_status "Checking application health..."
    
    # Wait for application to start
    sleep 5
    
    # Check health endpoint
    if curl -f http://localhost:5000/health &> /dev/null; then
        print_success "Application is healthy"
        curl -s http://localhost:5000/health | python -m json.tool
    else
        print_error "Application health check failed"
        exit 1
    fi
}

# Main script logic
main() {
    # Parse command line arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                show_usage
                exit 0
                ;;
            -v|--verbose)
                set -x
                shift
                ;;
            start)
                check_prerequisites
                start_app
                exit 0
                ;;
            build)
                check_prerequisites
                build_images
                exit 0
                ;;
            test)
                check_prerequisites
                run_tests
                exit 0
                ;;
            stop)
                stop_services
                exit 0
                ;;
            clean)
                cleanup
                exit 0
                ;;
            logs)
                show_logs
                exit 0
                ;;
            health)
                check_health
                exit 0
                ;;
            *)
                print_error "Unknown command: $1"
                show_usage
                exit 1
                ;;
        esac
    done
    
    # If no command provided, show usage
    show_usage
}

# Run main function with all arguments
main "$@"
