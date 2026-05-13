#!/usr/bin/env python
"""
Comprehensive project test to verify all components are working together.
Tests backend server, API endpoints, and Gemini integration.
"""

import subprocess
import time
import requests
import json
import sys
import os
from pathlib import Path

# Colors for output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"
CHECK = "✓"
CROSS = "✗"

class ProjectTester:
    def __init__(self):
        self.backend_process = None
        self.base_url = "http://127.0.0.1:8000"
        self.results = []
        self.passed = 0
        self.failed = 0

    def print_header(self, text):
        print(f"\n{BLUE}{'='*60}")
        print(f"{text}")
        print(f"{'='*60}{RESET}\n")

    def print_test(self, name, passed, message=""):
        status = f"{GREEN}{CHECK} PASS{RESET}" if passed else f"{RED}{CROSS} FAIL{RESET}"
        print(f"{status} - {name}")
        if message:
            print(f"     {YELLOW}{message}{RESET}")
        if passed:
            self.passed += 1
        else:
            self.failed += 1
        self.results.append((name, passed, message))

    def test_backend_startup(self):
        """Test if backend server starts successfully"""
        self.print_header("1. Testing Backend Server Startup")
        
        try:
            # Start backend server in background
            backend_dir = Path(__file__).parent / "backend"
            cmd = [
                sys.executable, "-m", "uvicorn",
                "app.main:app",
                "--host", "127.0.0.1",
                "--port", "8000",
                "--log-level", "error"
            ]
            
            self.backend_process = subprocess.Popen(
                cmd,
                cwd=str(backend_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Wait for server to start
            time.sleep(3)
            
            # Check if process is still running
            if self.backend_process.poll() is None:
                self.print_test("Backend Server Startup", True, "Server started successfully")
                return True
            else:
                _, stderr = self.backend_process.communicate()
                self.print_test("Backend Server Startup", False, f"Server exited: {stderr[:100]}")
                return False
                
        except Exception as e:
            self.print_test("Backend Server Startup", False, str(e))
            return False

    def test_health_endpoint(self):
        """Test health check endpoint"""
        self.print_header("2. Testing API Health Endpoint")
        
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                self.print_test("Health Endpoint", True, f"Status: {data.get('status')}")
                return True
            else:
                self.print_test("Health Endpoint", False, f"Status Code: {response.status_code}")
                return False
        except requests.exceptions.ConnectionError:
            self.print_test("Health Endpoint", False, "Cannot connect to server")
            return False
        except Exception as e:
            self.print_test("Health Endpoint", False, str(e))
            return False

    def test_api_docs(self):
        """Test API documentation endpoint"""
        self.print_header("3. Testing API Documentation")
        
        try:
            response = requests.get(f"{self.base_url}/api/docs", timeout=5)
            if response.status_code == 200:
                self.print_test("API Docs Endpoint", True, "Swagger UI available")
                return True
            else:
                self.print_test("API Docs Endpoint", False, f"Status Code: {response.status_code}")
                return False
        except Exception as e:
            self.print_test("API Docs Endpoint", False, str(e))
            return False

    def test_generator_endpoint(self):
        """Test question generator endpoint"""
        self.print_header("4. Testing Question Generator Endpoint")
        
        try:
            payload = {
                "topic": "Photosynthesis",
                "num_questions": 2,
                "difficulty": "medium",
                "include_model_answer": True
            }
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                if "questions" in data and len(data["questions"]) > 0:
                    self.print_test(
                        "Generator Endpoint",
                        True,
                        f"Generated {len(data['questions'])} questions"
                    )
                    return True
                else:
                    self.print_test("Generator Endpoint", False, "No questions in response")
                    return False
            else:
                self.print_test(
                    "Generator Endpoint",
                    False,
                    f"Status Code: {response.status_code}"
                )
                return False
        except requests.exceptions.Timeout:
            self.print_test("Generator Endpoint", False, "Request timeout")
            return False
        except Exception as e:
            self.print_test("Generator Endpoint", False, str(e))
            return False

    def test_evaluator_endpoint(self):
        """Test answer evaluator endpoint"""
        self.print_header("5. Testing Answer Evaluator Endpoint")
        
        try:
            payload = {
                "question": "What is photosynthesis?",
                "student_answer": "Photosynthesis is the process by which plants convert sunlight into chemical energy.",
                "model_answer": "Photosynthesis is the process where plants use sunlight, water, and CO2 to produce glucose and oxygen.",
                "question_type": "short_answer"
            }
            
            response = requests.post(
                f"{self.base_url}/api/evaluate/single",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                if "score" in data and "feedback" in data:
                    self.print_test(
                        "Evaluator Endpoint",
                        True,
                        f"Score: {data['score']}/100"
                    )
                    return True
                else:
                    self.print_test("Evaluator Endpoint", False, "Invalid response format")
                    return False
            else:
                self.print_test(
                    "Evaluator Endpoint",
                    False,
                    f"Status Code: {response.status_code}"
                )
                return False
        except requests.exceptions.Timeout:
            self.print_test("Evaluator Endpoint", False, "Request timeout")
            return False
        except Exception as e:
            self.print_test("Evaluator Endpoint", False, str(e))
            return False

    def test_analyser_endpoint(self):
        """Test analyser endpoint"""
        self.print_header("6. Testing Analyser Endpoint")
        
        try:
            payload = {
                "questions": [
                    {
                        "question": "What is photosynthesis?",
                        "difficulty": "medium",
                        "bloom_level": "understanding"
                    }
                ]
            }
            
            response = requests.post(
                f"{self.base_url}/api/analyse",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                self.print_test("Analyser Endpoint", True, "Analysis completed")
                return True
            elif response.status_code == 404:
                self.print_test("Analyser Endpoint", False, "Endpoint not found/not implemented")
                return False
            else:
                self.print_test(
                    "Analyser Endpoint",
                    False,
                    f"Status Code: {response.status_code}"
                )
                return False
        except requests.exceptions.Timeout:
            self.print_test("Analyser Endpoint", False, "Request timeout")
            return False
        except Exception as e:
            self.print_test("Analyser Endpoint", False, str(e))
            return False

    def test_frontend_setup(self):
        """Test if frontend is properly set up"""
        self.print_header("7. Testing Frontend Setup")
        
        try:
            frontend_dir = Path(__file__).parent / "app"
            package_json = frontend_dir / "package.json"
            
            if package_json.exists():
                self.print_test("package.json", True, "Found")
            else:
                self.print_test("package.json", False, "Not found")
                return False
            
            # Check for node_modules
            node_modules = frontend_dir / "node_modules"
            if node_modules.exists():
                self.print_test("node_modules", True, "Dependencies installed")
            else:
                self.print_test("node_modules", False, "Run 'npm install' in app/ directory")
                return False
            
            # Check for vite config
            vite_config = frontend_dir / "vite.config.ts"
            if vite_config.exists():
                self.print_test("Vite Config", True, "Found")
            else:
                self.print_test("Vite Config", False, "Not found")
                return False
            
            return True
            
        except Exception as e:
            self.print_test("Frontend Setup", False, str(e))
            return False

    def test_backend_dependencies(self):
        """Test if backend dependencies are installed"""
        self.print_header("8. Testing Backend Dependencies")
        
        try:
            # Check for key dependencies
            required_packages = [
                "fastapi",
                "uvicorn",
                "pydantic",
                "pydantic_settings",
                "google.genai"
            ]
            
            all_ok = True
            for package in required_packages:
                try:
                    __import__(package.replace(".", "_"))
                    self.print_test(f"Package: {package}", True)
                except ImportError:
                    self.print_test(f"Package: {package}", False, "Not installed")
                    all_ok = False
            
            return all_ok
            
        except Exception as e:
            self.print_test("Backend Dependencies", False, str(e))
            return False

    def test_env_configuration(self):
        """Test if environment configuration is set up"""
        self.print_header("9. Testing Environment Configuration")
        
        try:
            backend_dir = Path(__file__).parent / "backend"
            env_file = backend_dir / ".env"
            env_example = Path(__file__).parent / ".env.example"
            
            if env_file.exists():
                self.print_test(".env File", True, "Configuration file found")
            else:
                self.print_test(
                    ".env File",
                    False,
                    "Create .env file (see .env.example)"
                )
            
            if env_example.exists():
                self.print_test(".env.example", True, "Template available")
            else:
                self.print_test(".env.example", False, "Not found")
            
            return env_file.exists()
            
        except Exception as e:
            self.print_test("Environment Configuration", False, str(e))
            return False

    def cleanup(self):
        """Clean up resources"""
        if self.backend_process and self.backend_process.poll() is None:
            self.backend_process.terminate()
            self.backend_process.wait(timeout=5)

    def print_summary(self):
        """Print test summary"""
        self.print_header("Test Summary")
        
        total = self.passed + self.failed
        pass_rate = (self.passed / total * 100) if total > 0 else 0
        
        print(f"Total Tests: {total}")
        print(f"{GREEN}Passed: {self.passed}{RESET}")
        print(f"{RED}Failed: {self.failed}{RESET}")
        print(f"Pass Rate: {pass_rate:.1f}%")
        
        if self.failed == 0:
            print(f"\n{GREEN}{'='*60}")
            print(f"🎉 ALL TESTS PASSED! Project is working correctly!")
            print(f"{'='*60}{RESET}")
        else:
            print(f"\n{YELLOW}{'='*60}")
            print(f"⚠️  Some tests failed. Please review the errors above.")
            print(f"{'='*60}{RESET}")

    def run_all_tests(self):
        """Run all tests"""
        print(f"\n{BLUE}")
        print("╔════════════════════════════════════════════════════════════╗")
        print("║      LLMPrototype - Comprehensive Project Test Suite       ║")
        print("╚════════════════════════════════════════════════════════════╝")
        print(f"{RESET}")
        
        try:
            # Run tests in sequence
            self.test_backend_dependencies()
            self.test_env_configuration()
            
            if self.test_backend_startup():
                self.test_health_endpoint()
                self.test_api_docs()
                self.test_generator_endpoint()
                self.test_evaluator_endpoint()
                self.test_analyser_endpoint()
            else:
                print(f"\n{RED}Backend failed to start. Skipping API tests.{RESET}")
            
            self.test_frontend_setup()
            
        except KeyboardInterrupt:
            print(f"\n{YELLOW}Tests interrupted by user{RESET}")
        except Exception as e:
            print(f"\n{RED}Unexpected error: {e}{RESET}")
        finally:
            self.cleanup()
            self.print_summary()

if __name__ == "__main__":
    tester = ProjectTester()
    tester.run_all_tests()
