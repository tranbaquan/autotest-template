"""Reporting helper utilities for test result management."""

import os
import json
import csv
import logging
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional
import platform


class ReportingHelper:
    """Helper class for generating and managing test reports."""

    def __init__(self):
        """Initialize ReportingHelper."""
        self.logger = logging.getLogger(__name__)
        self.reports_dir = os.path.join(os.getcwd(), "reports")
        self.logs_dir = os.path.join(os.getcwd(), "logs")

        # Ensure directories exist
        os.makedirs(self.reports_dir, exist_ok=True)
        os.makedirs(self.logs_dir, exist_ok=True)

        self.test_results = []
        self.test_session_info = {}

    def initialize_session(self, session_info: Optional[Dict[str, Any]] = None) -> None:
        """Initialize test session with metadata."""
        self.test_session_info = {
            'session_id': datetime.now().strftime("%Y%m%d_%H%M%S"),
            'start_time': datetime.now(timezone.utc).isoformat(),
            'platform': platform.platform(),
            'python_version': platform.python_version(),
            'test_framework': 'pytest-bdd',
            'browser': session_info.get('browser', 'chrome') if session_info else 'chrome',
            'environment': session_info.get('environment', 'dev') if session_info else 'dev'
        }

        if session_info:
            self.test_session_info.update(session_info)

        self.logger.info(f"Test session initialized: {self.test_session_info['session_id']}")

    def add_test_result(self, test_result: Dict[str, Any]) -> None:
        """Add a test result to the session."""
        # Ensure required fields exist
        default_result = {
            'test_name': '',
            'status': 'unknown',
            'start_time': datetime.now(timezone.utc).isoformat(),
            'end_time': datetime.now(timezone.utc).isoformat(),
            'duration': 0.0,
            'feature': '',
            'scenario': '',
            'steps': [],
            'error_message': '',
            'error_traceback': '',
            'screenshots': [],
            'browser_logs': [],
            'tags': []
        }

        # Merge with provided data
        result = {**default_result, **test_result}

        # Calculate duration if not provided
        if 'start_time' in test_result and 'end_time' in test_result:
            try:
                start = datetime.fromisoformat(test_result['start_time'].replace('Z', '+00:00'))
                end = datetime.fromisoformat(test_result['end_time'].replace('Z', '+00:00'))
                result['duration'] = (end - start).total_seconds()
            except:
                pass

        self.test_results.append(result)
        self.logger.debug(f"Added test result: {result['test_name']} - {result['status']}")

    def generate_summary_report(self) -> Dict[str, Any]:
        """Generate summary report of test results."""
        total_tests = len(self.test_results)
        passed_tests = len([r for r in self.test_results if r['status'] == 'passed'])
        failed_tests = len([r for r in self.test_results if r['status'] == 'failed'])
        skipped_tests = len([r for r in self.test_results if r['status'] == 'skipped'])

        total_duration = sum(r['duration'] for r in self.test_results)

        summary = {
            'session_info': self.test_session_info,
            'summary': {
                'total_tests': total_tests,
                'passed': passed_tests,
                'failed': failed_tests,
                'skipped': skipped_tests,
                'pass_rate': (passed_tests / total_tests * 100) if total_tests > 0 else 0,
                'total_duration': total_duration,
                'average_duration': total_duration / total_tests if total_tests > 0 else 0
            },
            'failed_tests': [
                {
                    'name': r['test_name'],
                    'feature': r['feature'],
                    'scenario': r['scenario'],
                    'error': r['error_message'],
                    'duration': r['duration']
                }
                for r in self.test_results if r['status'] == 'failed'
            ],
            'feature_summary': self._generate_feature_summary(),
            'tag_summary': self._generate_tag_summary()
        }

        return summary

    def _generate_feature_summary(self) -> Dict[str, Dict[str, Any]]:
        """Generate summary by feature."""
        feature_summary = {}

        for result in self.test_results:
            feature = result.get('feature', 'Unknown')
            if feature not in feature_summary:
                feature_summary[feature] = {
                    'total': 0,
                    'passed': 0,
                    'failed': 0,
                    'skipped': 0,
                    'duration': 0.0
                }

            feature_summary[feature]['total'] += 1
            feature_summary[feature][result['status']] += 1
            feature_summary[feature]['duration'] += result['duration']

        # Calculate pass rates
        for feature_data in feature_summary.values():
            total = feature_data['total']
            feature_data['pass_rate'] = (feature_data['passed'] / total * 100) if total > 0 else 0

        return feature_summary

    def _generate_tag_summary(self) -> Dict[str, Dict[str, Any]]:
        """Generate summary by tags."""
        tag_summary = {}

        for result in self.test_results:
            tags = result.get('tags', [])
            for tag in tags:
                if tag not in tag_summary:
                    tag_summary[tag] = {
                        'total': 0,
                        'passed': 0,
                        'failed': 0,
                        'skipped': 0,
                        'duration': 0.0
                    }

                tag_summary[tag]['total'] += 1
                tag_summary[tag][result['status']] += 1
                tag_summary[tag]['duration'] += result['duration']

        # Calculate pass rates
        for tag_data in tag_summary.values():
            total = tag_data['total']
            tag_data['pass_rate'] = (tag_data['passed'] / total * 100) if total > 0 else 0

        return tag_summary

    def save_json_report(self, filename: Optional[str] = None) -> str:
        """Save detailed JSON report."""
        if filename is None:
            session_id = self.test_session_info.get('session_id', 'unknown')
            filename = f"test_report_{session_id}.json"

        filepath = os.path.join(self.reports_dir, filename)

        report_data = {
            'session_info': self.test_session_info,
            'summary': self.generate_summary_report()['summary'],
            'detailed_results': self.test_results,
            'generated_at': datetime.now(timezone.utc).isoformat()
        }

        try:
            with open(filepath, 'w') as f:
                json.dump(report_data, f, indent=2, default=str)
            self.logger.info(f"JSON report saved: {filepath}")
            return filepath
        except Exception as e:
            self.logger.error(f"Failed to save JSON report: {e}")
            return ""

    def save_csv_report(self, filename: Optional[str] = None) -> str:
        """Save CSV report with test results."""
        if filename is None:
            session_id = self.test_session_info.get('session_id', 'unknown')
            filename = f"test_results_{session_id}.csv"

        filepath = os.path.join(self.reports_dir, filename)

        try:
            with open(filepath, 'w', newline='') as f:
                if self.test_results:
                    fieldnames = [
                        'test_name', 'status', 'feature', 'scenario',
                        'duration', 'start_time', 'end_time',
                        'error_message', 'tags'
                    ]
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()

                    for result in self.test_results:
                        row = {key: result.get(key, '') for key in fieldnames}
                        # Convert tags list to string
                        row['tags'] = ', '.join(result.get('tags', []))
                        writer.writerow(row)

            self.logger.info(f"CSV report saved: {filepath}")
            return filepath
        except Exception as e:
            self.logger.error(f"Failed to save CSV report: {e}")
            return ""

    def generate_html_summary(self) -> str:
        """Generate HTML summary report."""
        summary = self.generate_summary_report()

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Test Report - {summary['session_info']['session_id']}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
                .summary {{ margin: 20px 0; }}
                .passed {{ color: green; }}
                .failed {{ color: red; }}
                .skipped {{ color: orange; }}
                table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
                .feature-summary, .tag-summary {{ margin: 20px 0; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Test Execution Report</h1>
                <p><strong>Session ID:</strong> {summary['session_info']['session_id']}</p>
                <p><strong>Environment:</strong> {summary['session_info'].get('environment', 'N/A')}</p>
                <p><strong>Browser:</strong> {summary['session_info'].get('browser', 'N/A')}</p>
                <p><strong>Platform:</strong> {summary['session_info']['platform']}</p>
                <p><strong>Start Time:</strong> {summary['session_info']['start_time']}</p>
            </div>

            <div class="summary">
                <h2>Test Summary</h2>
                <p><strong>Total Tests:</strong> {summary['summary']['total_tests']}</p>
                <p><strong class="passed">Passed:</strong> {summary['summary']['passed']}</p>
                <p><strong class="failed">Failed:</strong> {summary['summary']['failed']}</p>
                <p><strong class="skipped">Skipped:</strong> {summary['summary']['skipped']}</p>
                <p><strong>Pass Rate:</strong> {summary['summary']['pass_rate']:.1f}%</p>
                <p><strong>Total Duration:</strong> {summary['summary']['total_duration']:.2f}s</p>
            </div>

            <div class="feature-summary">
                <h2>Results by Feature</h2>
                <table>
                    <tr>
                        <th>Feature</th>
                        <th>Total</th>
                        <th>Passed</th>
                        <th>Failed</th>
                        <th>Skipped</th>
                        <th>Pass Rate</th>
                        <th>Duration</th>
                    </tr>
        """

        for feature, data in summary['feature_summary'].items():
            html_content += f"""
                    <tr>
                        <td>{feature}</td>
                        <td>{data['total']}</td>
                        <td class="passed">{data['passed']}</td>
                        <td class="failed">{data['failed']}</td>
                        <td class="skipped">{data['skipped']}</td>
                        <td>{data['pass_rate']:.1f}%</td>
                        <td>{data['duration']:.2f}s</td>
                    </tr>
            """

        html_content += """
                </table>
            </div>
        """

        if summary['failed_tests']:
            html_content += """
            <div class="failed-tests">
                <h2>Failed Tests</h2>
                <table>
                    <tr>
                        <th>Test Name</th>
                        <th>Feature</th>
                        <th>Scenario</th>
                        <th>Error</th>
                        <th>Duration</th>
                    </tr>
            """

            for failed_test in summary['failed_tests']:
                html_content += f"""
                    <tr>
                        <td>{failed_test['name']}</td>
                        <td>{failed_test['feature']}</td>
                        <td>{failed_test['scenario']}</td>
                        <td>{failed_test['error'][:100]}...</td>
                        <td>{failed_test['duration']:.2f}s</td>
                    </tr>
                """

            html_content += """
                </table>
            </div>
            """

        html_content += """
        </body>
        </html>
        """

        return html_content

    def save_html_report(self, filename: Optional[str] = None) -> str:
        """Save HTML report."""
        if filename is None:
            session_id = self.test_session_info.get('session_id', 'unknown')
            filename = f"test_report_{session_id}.html"

        filepath = os.path.join(self.reports_dir, filename)

        try:
            html_content = self.generate_html_summary()
            with open(filepath, 'w') as f:
                f.write(html_content)
            self.logger.info(f"HTML report saved: {filepath}")
            return filepath
        except Exception as e:
            self.logger.error(f"Failed to save HTML report: {e}")
            return ""

    def archive_old_reports(self, days_to_keep: int = 7) -> None:
        """Archive or delete old report files."""
        import glob
        from datetime import timedelta

        cutoff_date = datetime.now() - timedelta(days=days_to_keep)

        for pattern in ["*.json", "*.csv", "*.html"]:
            files = glob.glob(os.path.join(self.reports_dir, pattern))
            for file_path in files:
                try:
                    file_time = datetime.fromtimestamp(os.path.getctime(file_path))
                    if file_time < cutoff_date:
                        os.remove(file_path)
                        self.logger.info(f"Archived old report: {file_path}")
                except Exception as e:
                    self.logger.error(f"Failed to archive file {file_path}: {e}")

    def export_failed_tests(self, filename: Optional[str] = None) -> str:
        """Export failed tests to a separate file for analysis."""
        failed_tests = [r for r in self.test_results if r['status'] == 'failed']

        if not failed_tests:
            self.logger.info("No failed tests to export")
            return ""

        if filename is None:
            session_id = self.test_session_info.get('session_id', 'unknown')
            filename = f"failed_tests_{session_id}.json"

        filepath = os.path.join(self.reports_dir, filename)

        try:
            with open(filepath, 'w') as f:
                json.dump(failed_tests, f, indent=2, default=str)
            self.logger.info(f"Failed tests exported: {filepath}")
            return filepath
        except Exception as e:
            self.logger.error(f"Failed to export failed tests: {e}")
            return ""

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Calculate performance metrics from test results."""
        if not self.test_results:
            return {}

        durations = [r['duration'] for r in self.test_results if r['duration'] > 0]

        if not durations:
            return {}

        durations.sort()
        n = len(durations)

        return {
            'total_tests': len(self.test_results),
            'min_duration': min(durations),
            'max_duration': max(durations),
            'avg_duration': sum(durations) / n,
            'median_duration': durations[n // 2] if n % 2 == 1 else (durations[n // 2 - 1] + durations[n // 2]) / 2,
            'p95_duration': durations[int(n * 0.95)],
            'p99_duration': durations[int(n * 0.99)],
            'total_execution_time': sum(durations),
            'slowest_tests': sorted(
                [{'name': r['test_name'], 'duration': r['duration']} for r in self.test_results],
                key=lambda x: x['duration'], reverse=True
            )[:10]
        }