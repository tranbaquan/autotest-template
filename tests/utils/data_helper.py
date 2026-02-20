"""Data helper utilities for test data management."""

import json
import csv
import os
import random
import string
from typing import Dict, List, Any, Optional, Union
from faker import Faker
import logging


class DataHelper:
    """Helper class for managing test data."""

    def __init__(self):
        """Initialize DataHelper."""
        self.logger = logging.getLogger(__name__)
        self.faker = Faker()
        self.current_dir = os.path.dirname(__file__)
        self.data_dir = os.path.join(self.current_dir, "..", "..", "tests", "data")

        # Ensure data directory exists
        os.makedirs(self.data_dir, exist_ok=True)

    def load_json_data(self, filename: str) -> Dict[str, Any]:
        """Load test data from JSON file."""
        file_path = os.path.join(self.data_dir, filename)
        try:
            with open(file_path, 'r') as file:
                data = json.load(file)
            self.logger.info(f"Loaded JSON data from: {filename}")
            return data
        except FileNotFoundError:
            self.logger.warning(f"JSON file not found: {filename}")
            return {}
        except json.JSONDecodeError as e:
            self.logger.error(f"Error parsing JSON file {filename}: {e}")
            raise

    def save_json_data(self, data: Dict[str, Any], filename: str) -> None:
        """Save test data to JSON file."""
        file_path = os.path.join(self.data_dir, filename)
        try:
            with open(file_path, 'w') as file:
                json.dump(data, file, indent=2)
            self.logger.info(f"Saved JSON data to: {filename}")
        except Exception as e:
            self.logger.error(f"Error saving JSON file {filename}: {e}")
            raise

    def load_csv_data(self, filename: str) -> List[Dict[str, str]]:
        """Load test data from CSV file."""
        file_path = os.path.join(self.data_dir, filename)
        try:
            data = []
            with open(file_path, 'r') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    data.append(row)
            self.logger.info(f"Loaded CSV data from: {filename} ({len(data)} rows)")
            return data
        except FileNotFoundError:
            self.logger.warning(f"CSV file not found: {filename}")
            return []
        except Exception as e:
            self.logger.error(f"Error reading CSV file {filename}: {e}")
            raise

    def save_csv_data(self, data: List[Dict[str, str]], filename: str) -> None:
        """Save test data to CSV file."""
        file_path = os.path.join(self.data_dir, filename)
        try:
            if data:
                with open(file_path, 'w', newline='') as file:
                    writer = csv.DictWriter(file, fieldnames=data[0].keys())
                    writer.writeheader()
                    writer.writerows(data)
                self.logger.info(f"Saved CSV data to: {filename} ({len(data)} rows)")
        except Exception as e:
            self.logger.error(f"Error saving CSV file {filename}: {e}")
            raise

    def generate_user_data(self, count: int = 1) -> Union[Dict[str, str], List[Dict[str, str]]]:
        """Generate fake user data."""
        users = []
        for _ in range(count):
            user = {
                'first_name': self.faker.first_name(),
                'last_name': self.faker.last_name(),
                'email': self.faker.email(),
                'phone': self.faker.phone_number(),
                'address': self.faker.street_address(),
                'city': self.faker.city(),
                'state': self.faker.state(),
                'zip_code': self.faker.zipcode(),
                'country': self.faker.country(),
                'username': self.faker.user_name(),
                'password': self.generate_password(),
                'date_of_birth': self.faker.date_of_birth().strftime('%Y-%m-%d'),
                'ssn': self.faker.ssn(),
                'credit_card': self.faker.credit_card_number(),
                'company': self.faker.company()
            }
            users.append(user)

        return users[0] if count == 1 else users

    def generate_product_data(self, count: int = 1) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
        """Generate fake product data."""
        categories = ['Electronics', 'Clothing', 'Books', 'Home & Garden', 'Sports', 'Toys']
        products = []

        for _ in range(count):
            product = {
                'name': self.faker.catch_phrase(),
                'description': self.faker.text(max_nb_chars=200),
                'price': round(self.faker.random.uniform(10.0, 999.99), 2),
                'category': self.faker.random.choice(categories),
                'brand': self.faker.company(),
                'sku': self.generate_sku(),
                'stock_quantity': self.faker.random_int(min=0, max=100),
                'rating': round(self.faker.random.uniform(1.0, 5.0), 1),
                'reviews_count': self.faker.random_int(min=0, max=500),
                'dimensions': f"{self.faker.random_int(1, 50)}x{self.faker.random_int(1, 50)}x{self.faker.random_int(1, 50)} cm",
                'weight': f"{self.faker.random.uniform(0.1, 10.0):.1f} kg",
                'color': self.faker.color_name(),
                'manufacturer': self.faker.company()
            }
            products.append(product)

        return products[0] if count == 1 else products

    def generate_password(self, length: int = 12, include_special: bool = True) -> str:
        """Generate a random password."""
        characters = string.ascii_letters + string.digits
        if include_special:
            characters += "!@#$%^&*"

        password = ''.join(random.choice(characters) for _ in range(length))
        return password

    def generate_sku(self, prefix: str = "SKU", length: int = 8) -> str:
        """Generate a product SKU."""
        random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))
        return f"{prefix}-{random_part}"

    def generate_order_data(self) -> Dict[str, Any]:
        """Generate fake order data."""
        return {
            'order_id': self.generate_order_id(),
            'customer': self.generate_user_data(),
            'items': self.generate_product_data(count=random.randint(1, 5)),
            'order_date': self.faker.date_time_this_year().isoformat(),
            'total_amount': round(self.faker.random.uniform(20.0, 500.0), 2),
            'status': random.choice(['pending', 'processing', 'shipped', 'delivered', 'cancelled']),
            'shipping_address': {
                'street': self.faker.street_address(),
                'city': self.faker.city(),
                'state': self.faker.state(),
                'zip_code': self.faker.zipcode(),
                'country': self.faker.country()
            },
            'payment_method': random.choice(['credit_card', 'debit_card', 'paypal', 'cash'])
        }

    def generate_order_id(self) -> str:
        """Generate a unique order ID."""
        return f"ORD-{random.randint(100000, 999999)}"

    def get_test_credentials(self, user_type: str = "standard") -> Dict[str, str]:
        """Get predefined test credentials."""
        credentials = {
            "standard": {
                "username": "testuser@example.com",
                "password": "SecurePassword123"
            },
            "admin": {
                "username": "admin@example.com",
                "password": "AdminPass456"
            },
            "invalid": {
                "username": "invalid@example.com",
                "password": "wrongpassword"
            }
        }
        return credentials.get(user_type, credentials["standard"])

    def get_test_search_terms(self) -> List[str]:
        """Get predefined test search terms."""
        return [
            "laptop", "smartphone", "wireless headphones", "bluetooth speaker",
            "gaming chair", "mechanical keyboard", "wireless mouse", "tablet",
            "smartwatch", "camera", "drone", "fitness tracker"
        ]

    def get_test_product_categories(self) -> List[str]:
        """Get predefined product categories."""
        return [
            "Electronics", "Computers", "Phones", "Audio", "Gaming",
            "Accessories", "Home", "Books", "Clothing", "Sports"
        ]

    def create_test_data_set(self, name: str, data: Dict[str, Any]) -> None:
        """Create and save a named test data set."""
        filename = f"{name}_test_data.json"
        self.save_json_data(data, filename)

    def load_test_data_set(self, name: str) -> Dict[str, Any]:
        """Load a named test data set."""
        filename = f"{name}_test_data.json"
        return self.load_json_data(filename)

    def randomize_string(self, base_string: str, suffix_length: int = 4) -> str:
        """Add random suffix to a string for uniqueness."""
        suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=suffix_length))
        return f"{base_string}_{suffix}"

    def get_random_item_from_list(self, items: List[Any]) -> Any:
        """Get a random item from a list."""
        return random.choice(items) if items else None

    def filter_data_by_criteria(self, data: List[Dict[str, Any]], criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Filter data list by given criteria."""
        filtered_data = []
        for item in data:
            match = True
            for key, value in criteria.items():
                if key not in item or item[key] != value:
                    match = False
                    break
            if match:
                filtered_data.append(item)
        return filtered_data

    def generate_performance_test_data(self, count: int) -> List[Dict[str, Any]]:
        """Generate large dataset for performance testing."""
        self.logger.info(f"Generating {count} records for performance testing...")

        data = []
        for i in range(count):
            record = {
                'id': i + 1,
                'user': self.generate_user_data(),
                'product': self.generate_product_data(),
                'order': self.generate_order_data(),
                'timestamp': self.faker.date_time_this_year().isoformat()
            }
            data.append(record)

            if (i + 1) % 1000 == 0:
                self.logger.info(f"Generated {i + 1} records...")

        self.logger.info(f"Performance test data generation completed: {count} records")
        return data

    def cleanup_temp_data(self) -> None:
        """Clean up temporary test data files."""
        temp_dir = os.path.join(self.data_dir, "temp")
        if os.path.exists(temp_dir):
            import shutil
            shutil.rmtree(temp_dir)
            self.logger.info("Temporary test data cleaned up")


# Convenience functions
def get_data_helper() -> DataHelper:
    """Get DataHelper instance."""
    return DataHelper()


def generate_test_user() -> Dict[str, str]:
    """Generate a single test user."""
    return DataHelper().generate_user_data()


def generate_test_product() -> Dict[str, Any]:
    """Generate a single test product."""
    return DataHelper().generate_product_data()


def get_standard_credentials() -> Dict[str, str]:
    """Get standard test credentials."""
    return DataHelper().get_test_credentials("standard")