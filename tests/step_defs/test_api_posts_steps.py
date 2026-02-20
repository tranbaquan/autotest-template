"""Step definitions for API Posts testing."""

from pytest_bdd import scenarios, given, when, then, parsers
import json


# Load all scenarios from the API posts feature file
scenarios('../features/api_posts.feature')


# Test data storage for CRUD operations
_test_data = {}


@given('I have a new post with the following data')
def prepare_new_post_data(datatable):
    """Prepare data for creating a new post."""
    post_data = {}
    for row in datatable:
        field_name = row['field']
        field_value = row['value']

        # Convert string values to appropriate types
        if field_value.isdigit():
            field_value = int(field_value)

        post_data[field_name] = field_value

    _test_data['new_post'] = post_data


@given('I have updated post data')
def prepare_updated_post_data(datatable):
    """Prepare data for updating a post."""
    post_data = {}
    for row in datatable:
        field_name = row['field']
        field_value = row['value']

        # Convert string values to appropriate types
        if field_value.isdigit():
            field_value = int(field_value)

        post_data[field_name] = field_value

    _test_data['updated_post'] = post_data


@given('I have partial post data')
def prepare_partial_post_data(datatable):
    """Prepare partial data for updating a post."""
    post_data = {}
    for row in datatable:
        field_name = row['field']
        field_value = row['value']

        # Convert string values to appropriate types
        if field_value.isdigit():
            field_value = int(field_value)

        post_data[field_name] = field_value

    _test_data['partial_post'] = post_data


@when('I send a POST request to "<endpoint>" with the post data')
@when(parsers.parse('I send a POST request to "{endpoint}" with the post data'))
def send_post_request_with_data(api_helper, endpoint):
    """Send a POST request with the prepared post data."""
    post_data = _test_data.get('new_post', {})
    response = api_helper.post(endpoint, json_data=post_data)
    api_helper.last_response = response


@when('I send a PUT request to "<endpoint>" with the updated data')
@when(parsers.parse('I send a PUT request to "{endpoint}" with the updated data'))
def send_put_request_with_data(api_helper, endpoint):
    """Send a PUT request with the prepared updated data."""
    post_data = _test_data.get('updated_post', {})
    response = api_helper.put(endpoint, json_data=post_data)
    api_helper.last_response = response


@when('I send a PATCH request to "<endpoint>" with the partial data')
@when(parsers.parse('I send a PATCH request to "{endpoint}" with the partial data'))
def send_patch_request_with_data(api_helper, endpoint):
    """Send a PATCH request with the prepared partial data."""
    post_data = _test_data.get('partial_post', {})
    response = api_helper.patch(endpoint, json_data=post_data)
    api_helper.last_response = response


@when('I send a DELETE request to "<endpoint>"')
@when(parsers.parse('I send a DELETE request to "{endpoint}"'))
def send_delete_request(api_helper, endpoint):
    """Send a DELETE request to the specified endpoint."""
    response = api_helper.delete(endpoint)
    api_helper.last_response = response


@then('the response should contain exactly <exact_count> posts')
@then(parsers.parse('the response should contain exactly {exact_count:d} posts'))
def verify_exact_post_count(api_helper, exact_count):
    """Verify that the response contains exactly the specified number of posts."""
    assert api_helper.validate_array_length(exact_count, exact=True), \
        f"Expected exactly {exact_count} posts in response"


@then('the response should contain at least <min_count> post')
@then('the response should contain at least <min_count> posts')
@then(parsers.parse('the response should contain at least {min_count:d} post'))
@then(parsers.parse('the response should contain at least {min_count:d} posts'))
def verify_minimum_post_count(api_helper, min_count):
    """Verify that the response contains at least the specified number of posts."""
    assert api_helper.validate_array_length(min_count, exact=False), \
        f"Expected at least {min_count} posts in response"


@then('each post should have the following fields')
def verify_post_fields(api_helper, datatable):
    """Verify that each post has the required fields with correct types."""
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
            f"Not all posts have the '{field_name}' field"

        # Check type of the field in the first post
        first_post = json_data[0]
        field_value = first_post.get(field_name)

        expected_python_type = type_mapping.get(expected_type.lower(), str)
        assert isinstance(field_value, expected_python_type), \
            f"Field '{field_name}' should be of type '{expected_type}', but got {type(field_value).__name__}"


@then('all posts should have userId equal to <user_id>')
@then(parsers.parse('all posts should have userId equal to {user_id:d}'))
def verify_all_posts_user_id(api_helper, user_id):
    """Verify that all posts have the specified userId."""
    response = api_helper.last_response
    json_data = response.get_json()

    for i, post in enumerate(json_data):
        assert post.get('userId') == user_id, \
            f"Post at index {i} has userId {post.get('userId')}, expected {user_id}"


@then('the response should have field "<field_name>" with integer value')
@then(parsers.parse('the response should have field "{field_name}" with integer value'))
def verify_field_is_integer(api_helper, field_name):
    """Verify that a field contains an integer value."""
    response = api_helper.last_response
    assert response.has_field(field_name), f"Field '{field_name}' not found in response"

    field_value = response.get_field_value(field_name)
    assert isinstance(field_value, int), f"Field '{field_name}' should be an integer, got {type(field_value).__name__}"
    assert field_value > 0, f"Field '{field_name}' should have a positive integer value"


@then('the response should have field "<field_name>" with value <expected_value>')
@then(parsers.parse('the response should have field "{field_name}" with value {expected_value:d}'))
def verify_field_has_integer_value(api_helper, field_name, expected_value):
    """Verify that a field has a specific integer value."""
    response = api_helper.last_response
    assert response.has_field(field_name), f"Field '{field_name}' not found in response"

    field_value = response.get_field_value(field_name)
    assert field_value == expected_value, \
        f"Field '{field_name}' should have value {expected_value}, but got {field_value}"


# Validation steps for different data types and patterns
@then('the response should have integer field "<field_name>" with value greater than <min_value>')
@then(parsers.parse('the response should have integer field "{field_name}" with value greater than {min_value:d}'))
def verify_integer_field_greater_than_posts(api_helper, field_name, min_value):
    """Verify that an integer field has a value greater than the specified minimum."""
    response = api_helper.last_response
    assert response.has_field(field_name), f"Field '{field_name}' not found in response"

    field_value = response.get_field_value(field_name)
    assert isinstance(field_value, int), f"Field '{field_name}' should be an integer"
    assert field_value > min_value, \
        f"Field '{field_name}' value {field_value} should be greater than {min_value}"


@then('the response should have string field "<field_name>" that is not empty')
@then(parsers.parse('the response should have string field "{field_name}" that is not empty'))
def verify_string_field_not_empty_posts(api_helper, field_name):
    """Verify that a string field is not empty."""
    response = api_helper.last_response
    assert response.has_field(field_name), f"Field '{field_name}' not found in response"

    field_value = response.get_field_value(field_name)
    assert isinstance(field_value, str), f"Field '{field_name}' should be a string"
    assert len(field_value.strip()) > 0, f"Field '{field_name}' should not be empty"


# Advanced validation steps
@then('the response data should match the sent post data')
def verify_response_matches_sent_data(api_helper):
    """Verify that the response data matches the data that was sent in the request."""
    response = api_helper.last_response
    json_data = response.get_json()

    # Get the original data that was sent
    sent_data = _test_data.get('new_post') or _test_data.get('updated_post') or _test_data.get('partial_post')
    assert sent_data, "No sent data available for comparison"

    # Verify each field in sent data exists in response with same value
    for field_name, expected_value in sent_data.items():
        assert field_name in json_data, f"Field '{field_name}' missing from response"
        actual_value = json_data[field_name]
        assert actual_value == expected_value, \
            f"Field '{field_name}': expected {expected_value}, got {actual_value}"


@then('the response should contain all original data plus updates')
def verify_response_contains_original_plus_updates(api_helper):
    """Verify that the response contains original data plus the updates for PATCH operations."""
    response = api_helper.last_response
    json_data = response.get_json()

    # For PATCH operations, we expect the partial data to be updated
    partial_data = _test_data.get('partial_post', {})

    # Verify the updated fields are present
    for field_name, expected_value in partial_data.items():
        assert field_name in json_data, f"Updated field '{field_name}' missing from response"
        actual_value = json_data[field_name]
        assert actual_value == expected_value, \
            f"Updated field '{field_name}': expected {expected_value}, got {actual_value}"

    # Verify that other required fields are still present (for posts: id, userId)
    required_fields = ['id', 'userId']
    for field_name in required_fields:
        assert field_name in json_data, f"Required field '{field_name}' missing from response"


# Performance and validation helpers
@then('I should be able to parse the response as valid JSON')
def verify_response_is_parseable_json(api_helper):
    """Verify that the response can be parsed as valid JSON."""
    response = api_helper.last_response
    assert response.is_json(), "Response is not valid JSON or cannot be parsed"

    # Additional check to ensure JSON data is not None
    json_data = response.get_json()
    assert json_data is not None, "Parsed JSON data should not be None"


@then('the response headers should contain content-type application/json')
def verify_content_type_is_json(api_helper):
    """Verify that the response content-type header indicates JSON."""
    response = api_helper.last_response
    content_type = response.headers.get('content-type', '').lower()
    assert 'application/json' in content_type, \
        f"Expected content-type to contain 'application/json', but got '{content_type}'"


# Utility steps for cleanup and debugging
@given('I clear the test data')
def clear_test_data():
    """Clear the test data storage."""
    global _test_data
    _test_data.clear()


@then('I print the current response for debugging')
def debug_print_response(api_helper):
    """Print the current response for debugging purposes."""
    if api_helper.last_response:
        print(f"\nDEBUG - Response Status: {api_helper.last_response.status_code}")
        print(f"DEBUG - Response Headers: {api_helper.last_response.headers}")
        if api_helper.last_response.is_json():
            json_data = api_helper.last_response.get_json()
            print(f"DEBUG - Response JSON: {json.dumps(json_data, indent=2)}")
        else:
            print(f"DEBUG - Response Text: {api_helper.last_response.text}")
    else:
        print("DEBUG - No response available")