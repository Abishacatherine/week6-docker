from flask import Flask, jsonify, request, render_template_string
import logging
import os
import time
import psutil
import json
from datetime import datetime, timezone
import threading
import signal
import sys
import importlib.metadata

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/app/logs/app.log') if os.path.exists('/app/logs') else logging.StreamHandler(),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

app = Flask(__name__)

# Application state for health checks
app_state = {
    'status': 'healthy',
    'start_time': datetime.now(timezone.utc).isoformat(),
    'version': '1.0.0',
    'environment': os.getenv('ENVIRONMENT', 'development')
}

# Simple HTML template for the home page
HOME_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Docker CI/CD Demo App</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }
        .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #333; text-align: center; }
        .endpoint { background: #f8f9fa; padding: 15px; margin: 10px 0; border-radius: 5px; border-left: 4px solid #007bff; }
        .status { color: #28a745; font-weight: bold; }
        .info { margin: 10px 0; }
        a { color: #007bff; text-decoration: none; }
        a:hover { text-decoration: underline; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🐳 Docker CI/CD Demo Application</h1>
        <div class="info">
            <p><strong>Status:</strong> <span class="status">{{ status }}</span></p>
            <p><strong>Version:</strong> {{ version }}</p>
            <p><strong>Environment:</strong> {{ environment }}</p>
            <p><strong>Started:</strong> {{ start_time }}</p>
        </div>

        <h2>Available Endpoints:</h2>
        <div class="endpoint">
            <strong>GET /</strong> - This home page
        </div>
        <div class="endpoint">
            <strong>GET /health</strong> - <a href="/health">Health check endpoint</a>
        </div>
        <div class="endpoint">
            <strong>GET /health/detailed</strong> - <a href="/health/detailed">Detailed health information</a>
        </div>
        <div class="endpoint">
            <strong>GET /api/info</strong> - <a href="/api/info">Application information</a>
        </div>
        <div class="endpoint">
            <strong>GET /api/metrics</strong> - <a href="/api/metrics">System metrics</a>
        </div>
        <div class="endpoint">
            <strong>POST /api/echo</strong> - Echo service for testing
        </div>
    </div>
</body>
</html>
'''

@app.route('/')
def home():
    """Home page with application information"""
    logger.info("Home page accessed")
    return render_template_string(HOME_TEMPLATE, **app_state)

@app.route('/health')
def health_check():
    """Basic health check endpoint"""
    logger.info("Health check accessed")
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now(timezone.utc).isoformat(),
        'service': 'docker-cicd-demo'
    }), 200

@app.route('/health/detailed')
def detailed_health_check():
    """Detailed health check with system information"""
    logger.info("Detailed health check accessed")

    try:
        # Get system metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')

        health_data = {
            'status': 'healthy',
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'service': 'docker-cicd-demo',
            'version': app_state['version'],
            'uptime_seconds': (datetime.now(timezone.utc) - datetime.fromisoformat(app_state['start_time'])).total_seconds(),
            'system': {
                'cpu_percent': cpu_percent,
                'memory': {
                    'total': memory.total,
                    'available': memory.available,
                    'percent': memory.percent
                },
                'disk': {
                    'total': disk.total,
                    'free': disk.free,
                    'percent': (disk.used / disk.total) * 100
                }
            },
            'environment': app_state['environment']
        }

        # Determine overall health status
        if cpu_percent > 90 or memory.percent > 90:
            health_data['status'] = 'degraded'
            return jsonify(health_data), 200

        return jsonify(health_data), 200

    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return jsonify({
            'status': 'unhealthy',
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'error': str(e)
        }), 503

@app.route('/api/info')
def app_info():
    """Application information endpoint"""
    logger.info("App info accessed")
    return jsonify({
        'name': 'Docker CI/CD Demo Application',
        'version': app_state['version'],
        'environment': app_state['environment'],
        'start_time': app_state['start_time'],
        'python_version': sys.version,
        'flask_version': importlib.metadata.version('flask')
    })

@app.route('/api/metrics')
def metrics():
    """System metrics endpoint"""
    logger.info("Metrics accessed")

    try:
        return jsonify({
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory': {
                'total': psutil.virtual_memory().total,
                'available': psutil.virtual_memory().available,
                'percent': psutil.virtual_memory().percent
            },
            'disk_usage': {
                'total': psutil.disk_usage('/').total,
                'free': psutil.disk_usage('/').free,
                'percent': (psutil.disk_usage('/').used / psutil.disk_usage('/').total) * 100
            }
        })
    except Exception as e:
        logger.error(f"Metrics collection failed: {str(e)}")
        return jsonify({'error': 'Failed to collect metrics'}), 500

@app.route('/api/echo', methods=['POST'])
def echo():
    """Echo service for testing POST requests"""
    logger.info("Echo service accessed")

    try:
        data = request.get_json() or {}
        return jsonify({
            'echo': data,
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'method': request.method,
            'headers': dict(request.headers)
        })
    except Exception as e:
        logger.error(f"Echo service failed: {str(e)}")
        return jsonify({'error': 'Failed to process request'}), 400

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    logger.warning(f"404 error: {request.url}")
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"500 error: {str(error)}")
    return jsonify({'error': 'Internal server error'}), 500

def signal_handler(sig, frame):
    """Handle graceful shutdown"""
    logger.info("Received shutdown signal, gracefully shutting down...")
    app_state['status'] = 'shutting_down'
    sys.exit(0)

if __name__ == '__main__':
    # Setup signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Create logs directory if it doesn't exist
    os.makedirs('/app/logs', exist_ok=True)

    logger.info("Starting Docker CI/CD Demo Application")
    logger.info(f"Environment: {app_state['environment']}")
    logger.info(f"Version: {app_state['version']}")

    # Run the application
    app.run(
        host='0.0.0.0',
        port=int(os.getenv('PORT', 5000)),
        debug=os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    )