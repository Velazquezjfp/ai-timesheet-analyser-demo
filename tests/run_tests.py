#!/usr/bin/env python3
"""
Test Runner Script for AI Timesheet Compliance Checker
Automates test execution and generates comprehensive reports
"""
import subprocess
import sys
import os
import json
import datetime
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class TestRunner:
    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.tests_dir = Path(__file__).parent
        self.results_dir = self.project_root / "tests_results"
        
        # Ensure results directory exists
        self.results_dir.mkdir(exist_ok=True)
        
        # Test configuration
        self.api_base_url = os.getenv("TEST_API_BASE_URL", "http://localhost:8000")
        
    def check_api_health(self):
        """Check if API is running and healthy"""
        try:
            import requests
            response = requests.get(f"{self.api_base_url}/health", timeout=5)
            if response.status_code == 200:
                print(f"✅ API is running and healthy at {self.api_base_url}")
                return True
            else:
                print(f"⚠️  API responded with status {response.status_code}")
                return False
        except requests.exceptions.ConnectionError:
            print(f"❌ Cannot connect to API at {self.api_base_url}")
            print("Please ensure the API server is running before executing tests")
            return False
        except Exception as e:
            print(f"❌ Error checking API health: {e}")
            return False
    
    def install_dependencies(self):
        """Install test dependencies"""
        print("📦 Installing test dependencies...")
        try:
            subprocess.run([
                sys.executable, "-m", "pip", "install", "-r", 
                str(self.tests_dir / "requirements.txt")
            ], check=True, capture_output=True, text=True)
            print("✅ Test dependencies installed successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            print(f"Error output: {e.stderr}")
            return False
    
    def run_tests(self, test_suite="all", verbose=True):
        """Run the test suite"""
        print(f"🧪 Running {test_suite} tests...")
        
        # Prepare pytest command
        cmd = [sys.executable, "-m", "pytest"]
        
        # Add test file selection based on suite
        if test_suite == "api":
            cmd.append("test_inference_api.py::TestInferenceAPI")
        elif test_suite == "stats":
            cmd.append("test_inference_api.py::TestStatisticsEndpoints")
        elif test_suite == "export":
            cmd.append("test_inference_api.py::TestExportEndpoint")
        elif test_suite == "edge":
            cmd.append("test_inference_api.py::TestEdgeCases")
        elif test_suite == "performance":
            cmd.extend(["-m", "performance"])
        elif test_suite == "all":
            cmd.append("test_inference_api.py")
        
        # Add verbosity
        if verbose:
            cmd.extend(["-v", "-s"])
        
        # Run from tests directory
        try:
            result = subprocess.run(
                cmd,
                cwd=self.tests_dir,
                capture_output=True,
                text=True,
                timeout=600  # 10 minutes timeout
            )
            
            # Always show output
            if result.stdout:
                print(result.stdout)
            if result.stderr:
                print(result.stderr, file=sys.stderr)
            
            return result.returncode == 0
            
        except subprocess.TimeoutExpired:
            print("❌ Tests timed out after 10 minutes")
            return False
        except Exception as e:
            print(f"❌ Error running tests: {e}")
            return False
    
    def generate_summary_report(self):
        """Generate a summary report from test results"""
        json_report_path = self.results_dir / "report.json"
        
        if not json_report_path.exists():
            print("⚠️  No JSON report found to generate summary")
            return
        
        try:
            with open(json_report_path, 'r') as f:
                report_data = json.load(f)
            
            summary = {
                "test_run_timestamp": datetime.datetime.now().isoformat(),
                "api_base_url": self.api_base_url,
                "summary": report_data.get("summary", {}),
                "total_duration": report_data.get("duration", 0),
                "tests_collected": report_data.get("summary", {}).get("total", 0),
                "tests_passed": report_data.get("summary", {}).get("passed", 0),
                "tests_failed": report_data.get("summary", {}).get("failed", 0),
                "tests_skipped": report_data.get("summary", {}).get("skipped", 0),
                "tests_errors": report_data.get("summary", {}).get("error", 0),
            }
            
            # Calculate pass rate
            total_tests = summary["tests_collected"]
            if total_tests > 0:
                summary["pass_rate"] = round((summary["tests_passed"] / total_tests) * 100, 2)
            else:
                summary["pass_rate"] = 0
            
            # Save summary
            summary_path = self.results_dir / "test_summary.json"
            with open(summary_path, 'w') as f:
                json.dump(summary, f, indent=2)
            
            # Print summary
            print("\n" + "="*50)
            print("📊 TEST EXECUTION SUMMARY")
            print("="*50)
            print(f"🕐 Timestamp: {summary['test_run_timestamp']}")
            print(f"🌐 API URL: {summary['api_base_url']}")
            print(f"📊 Tests Collected: {summary['tests_collected']}")
            print(f"✅ Tests Passed: {summary['tests_passed']}")
            print(f"❌ Tests Failed: {summary['tests_failed']}")
            print(f"⏭️  Tests Skipped: {summary['tests_skipped']}")
            print(f"🚨 Tests with Errors: {summary['tests_errors']}")
            print(f"📈 Pass Rate: {summary['pass_rate']}%")
            print(f"⏱️  Total Duration: {summary['total_duration']:.2f}s")
            print("="*50)
            
            # Show report locations
            print(f"\n📋 Detailed reports available at:")
            print(f"  • HTML Report: {self.results_dir / 'report.html'}")
            print(f"  • JSON Report: {self.results_dir / 'report.json'}")
            print(f"  • Coverage HTML: {self.results_dir / 'coverage_html' / 'index.html'}")
            print(f"  • Coverage XML: {self.results_dir / 'coverage.xml'}")
            print(f"  • Summary: {summary_path}")
            
        except Exception as e:
            print(f"⚠️  Error generating summary report: {e}")
    
    def run_full_test_suite(self):
        """Run the complete test workflow"""
        print("🚀 Starting AI Timesheet API Test Suite")
        print("="*50)
        
        # Step 1: Install dependencies
        if not self.install_dependencies():
            return False
        
        # Step 2: Check API health
        if not self.check_api_health():
            print("\n❌ Aborting tests - API is not available")
            return False
        
        # Step 3: Run tests
        print(f"\n🧪 Executing tests against {self.api_base_url}")
        success = self.run_tests()
        
        # Step 4: Generate summary report
        self.generate_summary_report()
        
        if success:
            print("\n🎉 All tests completed successfully!")
        else:
            print("\n⚠️  Some tests failed - check reports for details")
        
        return success


def main():
    """Main execution function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="AI Timesheet API Test Runner")
    parser.add_argument(
        "--suite", 
        choices=["all", "api", "stats", "export", "edge", "performance"],
        default="all",
        help="Test suite to run (default: all)"
    )
    parser.add_argument(
        "--no-health-check",
        action="store_true",
        help="Skip API health check before running tests"
    )
    parser.add_argument(
        "--install-deps",
        action="store_true",
        help="Only install dependencies and exit"
    )
    
    args = parser.parse_args()
    
    runner = TestRunner()
    
    if args.install_deps:
        runner.install_dependencies()
        return
    
    if args.no_health_check:
        print("⚠️  Skipping API health check as requested")
        runner.install_dependencies()
        success = runner.run_tests(args.suite)
        runner.generate_summary_report()
    else:
        success = runner.run_full_test_suite()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()