"""Step definitions for API Comments testing."""

from pytest_bdd import scenarios, given, when, then, parsers
import re


# Load all scenarios from the API comments feature file
scenarios('../features/api_comments.feature')


@given('the API base URL is "<base_url>"')
@given(parsers.parse('the API base URL is "{base_url}"'))
def set_api_base_url(api_helper, base_url):
    """Set the base URL for API requests."""
    api_helper.set_base_url(base_url)


@when('I send a GET request to "<endpoint>"')
@when(parsers.parse('I send a GET request to "{endpoint}"'))
def send_get_request(api_helper, endpoint):
    """Send a GET request to the specified endpoint."""
    response = api_helper.get(endpoint)
    api_helper.last_response = response


@when('I send a GET request to "<endpoint>" with parameter "<param_name>" as "<param_value>"')
@when(parsers.parse('I send a GET request to "{endpoint}" with parameter "{param_name}" as "{param_value}"'))
def send_get_request_with_parameter(api_helper, endpoint, param_name, param_value):
    """Send a GET request with query parameters."""
    params = {param_name: param_value}
    response = api_helper.get(endpoint, params=params)
    api_helper.last_response = response


@then('the response status code should be <status_code>')
@then(parsers.parse('the response status code should be {status_code:d}'))
def verify_status_code(api_helper, status_code):
    """Verify the response status code."""
    assert api_helper.validate_status_code(status_code), \
        f"Expected status code {status_code}, but got {api_helper.last_response.status_code}"


@then('the response should be a JSON array')
def verify_response_is_json_array(api_helper):
    """Verify that the response is a JSON array."""
    response = api_helper.last_response
    assert response.is_json(), "Response is not valid JSON"

    json_data = response.get_json()
    assert isinstance(json_data, list), f"Expected JSON array, but got {type(json_data).__name__}"


@then('the response should be a JSON object')
def verify_response_is_json_object(api_helper):
    """Verify that the response is a JSON object."""
    response = api_helper.last_response
    assert response.is_json(), "Response is not valid JSON"

    json_data = response.get_json()
    assert isinstance(json_data, dict), f"Expected JSON object, but got {type(json_data).__name__}"


@then('the response should contain at least <min_count> comment')
@then('the response should contain at least <min_count> comments')
@then(parsers.parse('the response should contain at least {min_count:d} comment'))
@then(parsers.parse('the response should contain at least {min_count:d} comments'))
def verify_minimum_comment_count(api_helper, min_count):
    """Verify that the response contains at least the specified number of comments."""
    assert api_helper.validate_array_length(min_count, exact=False), \
        f"Expected at least {min_count} comments in response"


@then('the response should contain exactly <exact_count> comments')
@then(parsers.parse('the response should contain exactly {exact_count:d} comments'))
def verify_exact_comment_count(api_helper, exact_count):
    """Verify that the response contains exactly the specified number of comments."""
    assert api_helper.validate_array_length(exact_count, exact=True), \
        f"Expected exactly {exact_count} comments in response"


@then('each comment should have the following fields')
def verify_comment_fields(api_helper, datatable):
    """Verify that each comment has the required fields with correct types."""
    response = api_helper.last_response
    assert response.is_json(), "Response is not valid JSON"

    json_data = response.get_json()
    assert isinstance(json_data, list), "Response should be a JSON array"
    assert len(json_data) > 0, "Response array should not be empty"

    # Expected field types mapping
    type_mapping = {
        'integer': int,
        'string': str,
        'boolean': bool,
        'number': (int, float),
        'array': list,
        'object': dict
    }

    for row in datatable:
        field_name = row['field']
        expected_type = row['type']

        assert api_helper.validate_all_items_have_field(field_name), \
            f"Not all comments have the '{field_name}' field"

        # Check type of the field in the first comment
        first_comment = json_data[0]
        field_value = first_comment.get(field_name)

        expected_python_type = type_mapping.get(expected_type.lower(), str)
        assert isinstance(field_value, expected_python_type), \
            f"Field '{field_name}' should be of type '{expected_type}', but got {type(field_value).__name__}"


@then('all comments should have postId equal to <post_id>')
@then(parsers.parse('all comments should have postId equal to {post_id:d}'))
def verify_all_comments_post_id(api_helper, post_id):
    """Verify that all comments have the specified postId."""
    response = api_helper.last_response
    json_data = response.get_json()

    for i, comment in enumerate(json_data):
        assert comment.get('postId') == post_id, \
            f"Comment at index {i} has postId {comment.get('postId')}, expected {post_id}"


@then('the response should be empty')
def verify_response_is_empty(api_helper):
    """Verify that the response array is empty."""
    response = api_helper.last_response
    json_data = response.get_json()
    assert isinstance(json_data, list), "Response should be a JSON array"
    assert len(json_data) == 0, f"Expected empty array, but got {len(json_data)} items"


@then('the response should contain')
def verify_response_contains_fields(api_helper, datatable):
    """Verify that the response contains specific field-value pairs."""
    response = api_helper.last_response
    json_data = response.get_json()

    for row in datatable:
        field_name = row['field']
        expected_value = row['value']

        # Convert string values to appropriate types
        if expected_value.isdigit():
            expected_value = int(expected_value)
        elif expected_value.lower() in ['true', 'false']:
            expected_value = expected_value.lower() == 'true'

        assert api_helper.validate_field_value(field_name, expected_value), \
            f"Field '{field_name}' does not have the expected value '{expected_value}'"


@then('the response should have field "<field_name>" with value containing text')
@then(parsers.parse('the response should have field "{field_name}" with value containing text'))
def verify_field_contains_text(api_helper, field_name):
    """Verify that a field contains non-empty text."""
    response = api_helper.last_response
    assert response.has_field(field_name), f"Field '{field_name}' not found in response"

    field_value = response.get_field_value(field_name)
    assert isinstance(field_value, str), f"Field '{field_name}' should be a string"
    assert len(field_value.strip()) > 0, f"Field '{field_name}' should contain non-empty text"


@then('the response should have field "<field_name>" with a valid email format')
@then(parsers.parse('the response should have field "{field_name}" with a valid email format'))
def verify_field_is_valid_email(api_helper, field_name):
    """Verify that a field contains a valid email address."""
    response = api_helper.last_response
    assert response.has_field(field_name), f"Field '{field_name}' not found in response"

    email_value = response.get_field_value(field_name)
    assert isinstance(email_value, str), f"Field '{field_name}' should be a string"
    assert api_helper.validate_email_format(email_value), \
        f"Field '{field_name}' does not contain a valid email format: {email_value}"


@then('each comment should have all required fields')
def verify_all_required_fields(api_helper):
    """Verify that each comment has all required fields."""
    required_fields = ['postId', 'id', 'name', 'email', 'body']

    for field_name in required_fields:
        assert api_helper.validate_all_items_have_field(field_name), \
            f"Not all comments have the required field '{field_name}'"


@then('the response time should be less than <max_time> milliseconds')
@then(parsers.parse('the response time should be less than {max_time:d} milliseconds'))
def verify_response_time(api_helper, max_time):
    """Verify that the response time is within acceptable limits."""
    assert api_helper.validate_response_time(max_time), \
        f"Response time exceeded {max_time}ms limit"


@then('the response should have integer field "<field_name>" with value greater than <min_value>')
@then(parsers.parse('the response should have integer field "{field_name}" with value greater than {min_value:d}'))
def verify_integer_field_greater_than(api_helper, field_name, min_value):
    """Verify that an integer field has a value greater than the specified minimum."""
    response = api_helper.last_response
    assert response.has_field(field_name), f"Field '{field_name}' not found in response"

    field_value = response.get_field_value(field_name)
    assert isinstance(field_value, int), f"Field '{field_name}' should be an integer"
    assert field_value > min_value, \
        f"Field '{field_name}' value {field_value} should be greater than {min_value}"


@then('the response should have string field "<field_name>" that is not empty')
@then(parsers.parse('the response should have string field "{field_name}" that is not empty'))
def verify_string_field_not_empty(api_helper, field_name):
    """Verify that a string field is not empty."""
    response = api_helper.last_response
    assert response.has_field(field_name), f"Field '{field_name}' not found in response"

    field_value = response.get_field_value(field_name)
    assert isinstance(field_value, str), f"Field '{field_name}' should be a string"
    assert len(field_value.strip()) > 0, f"Field '{field_name}' should not be empty"


@then('the response should have string field "<field_name>" that matches email pattern')
@then(parsers.parse('the response should have string field "{field_name}" that matches email pattern'))
def verify_string_field_matches_email_pattern(api_helper, field_name):
    """Verify that a string field matches email pattern."""
    response = api_helper.last_response
    assert response.has_field(field_name), f"Field '{field_name}' not found in response"

    field_value = response.get_field_value(field_name)
    assert isinstance(field_value, str), f"Field '{field_name}' should be a string"

    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    assert re.match(email_pattern, field_value), \
        f"Field '{field_name}' value '{field_value}' does not match email pattern"


# Additional utility steps for debugging
@then('print response summary')
def print_response_summary_step(api_helper):
    """Print response summary for debugging purposes."""
    api_helper.print_response_summary()


@then('the response JSON should be valid')
def verify_response_json_valid(api_helper):
    """Verify that the response contains valid JSON."""
    response = api_helper.last_response
    assert response.is_json(), "Response does not contain valid JSON"