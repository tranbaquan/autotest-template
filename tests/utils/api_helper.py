"""API testing utility helpers for making HTTP requests and validating responses."""

import json
import time
import logging
import re
from typing import Dict, List, Any, Optional, Union, Tuple
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from pydantic import BaseModel, ValidationError


class APIResponse:
    """Class to encapsulate API response data."""

    def __init__(self, response: requests.Response):
        """Initialize APIResponse with requests.Response object."""
        self.response = response
        self.status_code = response.status_code
        self.headers = dict(response.headers)
        self.url = response.url
        self.elapsed_time = response.elapsed.total_seconds() * 1000  # in milliseconds
        self.request_method = response.request.method

        # Parse response body
        self.text = response.text
        self.content = response.content

        try:
            self.json_data = response.json() if response.text else None
        except json.JSONDecodeError:
            self.json_data = None

    def is_json(self) -> bool:
        """Check if response is JSON."""
        return self.json_data is not None

    def is_success(self) -> bool:
        """Check if response is successful (2xx status codes)."""
        return 200 <= self.status_code < 300

    def get_json(self) -> Union[Dict, List, Any]:
        """Get JSON data from response."""
        if not self.is_json():
            raise ValueError("Response is not valid JSON")
        return self.json_data

    def has_field(self, field_name: str) -> bool:
        """Check if JSON response has a specific field."""
        if not self.is_json():
            return False

        if isinstance(self.json_data, dict):
            return field_name in self.json_data
        elif isinstance(self.json_data, list) and len(self.json_data) > 0:
            return field_name in self.json_data[0] if isinstance(self.json_data[0], dict) else False
        return False

    def get_field_value(self, field_name: str) -> Any:
        """Get value of a specific field from JSON response."""
        if not self.is_json():
            raise ValueError("Response is not valid JSON")

        if isinstance(self.json_data, dict):
            return self.json_data.get(field_name)
        elif isinstance(self.json_data, list) and len(self.json_data) > 0:
            if isinstance(self.json_data[0], dict):
                return self.json_data[0].get(field_name)
        return None


class APIHelper:
    """Comprehensive API testing helper class."""

    def __init__(self, base_url: str = "", timeout: int = 30):
        """Initialize APIHelper with base URL and timeout."""
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.session = requests.Session()
        self.logger = logging.getLogger(__name__)

        # Configure retry strategy
        retry_strategy = Retry(
            total=3,
            status_forcelist=[429, 500, 502, 503, 504],
            backoff_factor=1,
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

        # Default headers
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': 'BDD-Automation-Framework/1.0'
        })

        self.last_response = None

    def set_base_url(self, base_url: str) -> None:
        """Set the base URL for API requests."""
        self.base_url = base_url.rstrip('/')

    def set_auth(self, auth: Tuple[str, str]) -> None:
        """Set basic authentication credentials."""
        self.session.auth = auth

    def set_bearer_token(self, token: str) -> None:
        """Set Bearer token for authentication."""
        self.session.headers.update({'Authorization': f'Bearer {token}'})

    def set_api_key(self, key_name: str, key_value: str, location: str = 'header') -> None:
        """Set API key for authentication."""
        if location.lower() == 'header':
            self.session.headers.update({key_name: key_value})
        elif location.lower() == 'query':
            # API key will be added to query parameters in request methods
            self._api_key_param = {key_name: key_value}

    def add_header(self, key: str, value: str) -> None:
        """Add custom header to all requests."""
        self.session.headers.update({key: value})

    def remove_header(self, key: str) -> None:
        """Remove header from all requests."""
        if key in self.session.headers:
            del self.session.headers[key]

    def _build_url(self, endpoint: str) -> str:
        """Build complete URL from base URL and endpoint."""
        if endpoint.startswith('http'):
            return endpoint
        return f"{self.base_url}{endpoint}"

    def _make_request(self, method: str, url: str, **kwargs) -> APIResponse:
        """Make HTTP request and return APIResponse object."""
        start_time = time.time()

        try:
            response = self.session.request(method, url, timeout=self.timeout, **kwargs)
            end_time = time.time()

            api_response = APIResponse(response)
            api_response.elapsed_time = (end_time - start_time) * 1000  # Convert to milliseconds

            self.last_response = api_response

            self.logger.info(
                f"{method} {url} - Status: {api_response.status_code}, "
                f"Time: {api_response.elapsed_time:.2f}ms"
            )

            return api_response

        except requests.exceptions.RequestException as e:
            self.logger.error(f"Request failed: {method} {url} - Error: {str(e)}")
            raise

    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None, **kwargs) -> APIResponse:
        """Make GET request."""
        url = self._build_url(endpoint)
        return self._make_request('GET', url, params=params, **kwargs)

    def post(self, endpoint: str, data: Optional[Dict[str, Any]] = None,
             json_data: Optional[Dict[str, Any]] = None, **kwargs) -> APIResponse:
        """Make POST request."""
        url = self._build_url(endpoint)
        if json_data:
            return self._make_request('POST', url, json=json_data, **kwargs)
        return self._make_request('POST', url, data=data, **kwargs)

    def put(self, endpoint: str, data: Optional[Dict[str, Any]] = None,
            json_data: Optional[Dict[str, Any]] = None, **kwargs) -> APIResponse:
        """Make PUT request."""
        url = self._build_url(endpoint)
        if json_data:
            return self._make_request('PUT', url, json=json_data, **kwargs)
        return self._make_request('PUT', url, data=data, **kwargs)

    def patch(self, endpoint: str, data: Optional[Dict[str, Any]] = None,
              json_data: Optional[Dict[str, Any]] = None, **kwargs) -> APIResponse:
        """Make PATCH request."""
        url = self._build_url(endpoint)
        if json_data:
            return self._make_request('PATCH', url, json=json_data, **kwargs)
        return self._make_request('PATCH', url, data=data, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> APIResponse:
        """Make DELETE request."""
        url = self._build_url(endpoint)
        return self._make_request('DELETE', url, **kwargs)

    def get_last_response(self) -> Optional[APIResponse]:
        """Get the last API response."""
        return self.last_response

    # Response validation methods
    def validate_status_code(self, expected_status: int, response: Optional[APIResponse] = None) -> bool:
        """Validate response status code."""
        response = response or self.last_response
        if not response:
            raise ValueError("No response available for validation")

        is_valid = response.status_code == expected_status
        if not is_valid:
            self.logger.error(f"Status code mismatch. Expected: {expected_status}, Got: {response.status_code}")
        return is_valid

    def validate_json_structure(self, expected_fields: List[str], response: Optional[APIResponse] = None) -> bool:
        """Validate that JSON response contains expected fields."""
        response = response or self.last_response
        if not response:
            raise ValueError("No response available for validation")

        if not response.is_json():
            self.logger.error("Response is not valid JSON")
            return False

        json_data = response.get_json()

        # Handle array responses - check first item
        if isinstance(json_data, list):
            if not json_data:
                self.logger.error("JSON array is empty")
                return False
            json_data = json_data[0]

        if not isinstance(json_data, dict):
            self.logger.error("JSON response is not an object")
            return False

        missing_fields = [field for field in expected_fields if field not in json_data]
        if missing_fields:
            self.logger.error(f"Missing required fields: {missing_fields}")
            return False

        return True

    def validate_field_type(self, field_name: str, expected_type: type,
                           response: Optional[APIResponse] = None) -> bool:
        """Validate the type of a specific field in JSON response."""
        response = response or self.last_response
        if not response:
            raise ValueError("No response available for validation")

        if not response.has_field(field_name):
            self.logger.error(f"Field '{field_name}' not found in response")
            return False

        field_value = response.get_field_value(field_name)
        if not isinstance(field_value, expected_type):
            self.logger.error(f"Field '{field_name}' type mismatch. Expected: {expected_type.__name__}, Got: {type(field_value).__name__}")
            return False

        return True

    def validate_field_value(self, field_name: str, expected_value: Any,
                            response: Optional[APIResponse] = None) -> bool:
        """Validate the value of a specific field in JSON response."""
        response = response or self.last_response
        if not response:
            raise ValueError("No response available for validation")

        if not response.has_field(field_name):
            self.logger.error(f"Field '{field_name}' not found in response")
            return False

        field_value = response.get_field_value(field_name)
        if field_value != expected_value:
            self.logger.error(f"Field '{field_name}' value mismatch. Expected: {expected_value}, Got: {field_value}")
            return False

        return True

    def validate_email_format(self, email: str) -> bool:
        """Validate email format using regex."""
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        is_valid = re.match(email_pattern, email) is not None
        if not is_valid:
            self.logger.error(f"Invalid email format: {email}")
        return is_valid

    def validate_response_time(self, max_time_ms: float, response: Optional[APIResponse] = None) -> bool:
        """Validate that response time is within acceptable limits."""
        response = response or self.last_response
        if not response:
            raise ValueError("No response available for validation")

        is_valid = response.elapsed_time <= max_time_ms
        if not is_valid:
            self.logger.error(f"Response time exceeded limit. Expected: ≤{max_time_ms}ms, Got: {response.elapsed_time:.2f}ms")
        return is_valid

    def validate_array_length(self, expected_length: int, exact: bool = True,
                             response: Optional[APIResponse] = None) -> bool:
        """Validate the length of JSON array response."""
        response = response or self.last_response
        if not response:
            raise ValueError("No response available for validation")

        if not response.is_json():
            self.logger.error("Response is not valid JSON")
            return False

        json_data = response.get_json()
        if not isinstance(json_data, list):
            self.logger.error("JSON response is not an array")
            return False

        actual_length = len(json_data)
        if exact:
            is_valid = actual_length == expected_length
            if not is_valid:
                self.logger.error(f"Array length mismatch. Expected: {expected_length}, Got: {actual_length}")
        else:
            is_valid = actual_length >= expected_length
            if not is_valid:
                self.logger.error(f"Array length too small. Expected: ≥{expected_length}, Got: {actual_length}")

        return is_valid

    def validate_all_items_have_field(self, field_name: str, response: Optional[APIResponse] = None) -> bool:
        """Validate that all items in JSON array have a specific field."""
        response = response or self.last_response
        if not response:
            raise ValueError("No response available for validation")

        if not response.is_json():
            self.logger.error("Response is not valid JSON")
            return False

        json_data = response.get_json()
        if not isinstance(json_data, list):
            self.logger.error("JSON response is not an array")
            return False

        for i, item in enumerate(json_data):
            if not isinstance(item, dict) or field_name not in item:
                self.logger.error(f"Item at index {i} missing field '{field_name}'")
                return False

        return True

    def extract_field_values(self, field_name: str, response: Optional[APIResponse] = None) -> List[Any]:
        """Extract values of a specific field from all items in JSON array."""
        response = response or self.last_response
        if not response:
            raise ValueError("No response available for extraction")

        if not response.is_json():
            raise ValueError("Response is not valid JSON")

        json_data = response.get_json()
        if isinstance(json_data, list):
            return [item.get(field_name) for item in json_data if isinstance(item, dict)]
        elif isinstance(json_data, dict):
            return [json_data.get(field_name)]
        return []

    def print_response_summary(self, response: Optional[APIResponse] = None) -> None:
        """Print a summary of the API response for debugging."""
        response = response or self.last_response
        if not response:
            print("No response available")
            return

        print(f"\n=== API Response Summary ===")
        print(f"URL: {response.url}")
        print(f"Method: {response.request_method}")
        print(f"Status Code: {response.status_code}")
        print(f"Response Time: {response.elapsed_time:.2f}ms")
        print(f"Content Type: {response.headers.get('content-type', 'Unknown')}")

        if response.is_json():
            json_data = response.get_json()
            print(f"Response Type: {'Array' if isinstance(json_data, list) else 'Object'}")
            if isinstance(json_data, list):
                print(f"Array Length: {len(json_data)}")
            print(f"Response Body: {json.dumps(json_data, indent=2)[:500]}...")
        else:
            print(f"Response Body: {response.text[:200]}...")

        print("=" * 30)