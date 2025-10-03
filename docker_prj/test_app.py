import unittest
import json
import sys
import os

# Add the current directory to the path so we can import app
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app

class TestFlaskApp(unittest.TestCase):
    def setUp(self):
        """Set up test client"""
        self.app = app.test_client()
        self.app.testing = True

    def test_home_page(self):
        """Test the home page"""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Docker CI/CD Demo Application', response.data)

    def test_health_check(self):
        """Test basic health check endpoint"""
        response = self.app.get('/health')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'healthy')
        self.assertIn('timestamp', data)
        self.assertEqual(data['service'], 'docker-cicd-demo')

    def test_detailed_health_check(self):
        """Test detailed health check endpoint"""
        response = self.app.get('/health/detailed')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('status', data)
        self.assertIn('system', data)
        self.assertIn('cpu_percent', data['system'])
        self.assertIn('memory', data['system'])
        self.assertIn('disk', data['system'])

    def test_app_info(self):
        """Test application info endpoint"""
        response = self.app.get('/api/info')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['name'], 'Docker CI/CD Demo Application')
        self.assertIn('version', data)
        self.assertIn('environment', data)

    def test_metrics(self):
        """Test metrics endpoint"""
        response = self.app.get('/api/metrics')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('timestamp', data)
        self.assertIn('cpu_percent', data)
        self.assertIn('memory', data)
        self.assertIn('disk_usage', data)

    def test_echo_service(self):
        """Test echo service"""
        test_data = {'message': 'Hello, World!', 'number': 42}
        response = self.app.post('/api/echo',
                                data=json.dumps(test_data),
                                content_type='application/json')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['echo'], test_data)
        self.assertIn('timestamp', data)
        self.assertEqual(data['method'], 'POST')

    def test_echo_service_empty_data(self):
        """Test echo service with empty data"""
        response = self.app.post('/api/echo',
                                data='{}',
                                content_type='application/json')
        self.assertEqual(response.status_code, 200)

        data = json.loads(response.data)
        self.assertEqual(data['echo'], {})

    def test_404_error(self):
        """Test 404 error handling"""
        response = self.app.get('/nonexistent')
        self.assertEqual(response.status_code, 404)
        
        data = json.loads(response.data)
        self.assertEqual(data['error'], 'Endpoint not found')

    def test_invalid_json_echo(self):
        """Test echo service with invalid JSON"""
        response = self.app.post('/api/echo',
                                data='invalid json',
                                content_type='application/json')
        self.assertEqual(response.status_code, 400)

if __name__ == '__main__':
    unittest.main()
