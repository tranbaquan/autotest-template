"""Configuration helper utilities for the automation framework."""

import os
import yaml
import json
import logging
from typing import Dict, Any, Optional


class ConfigHelper:
    """Helper class for handling configuration management."""

    def __init__(self, config_file_path: Optional[str] = None):
        """Initialize ConfigHelper with optional config file path."""
        self.logger = logging.getLogger(__name__)

        if config_file_path is None:
            # Default config path relative to this file
            current_dir = os.path.dirname(__file__)
            config_file_path = os.path.join(current_dir, "..", "..", "config", "config.yaml")

        self.config_file_path = os.path.abspath(config_file_path)
        self._config_data = None

    def load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        try:
            with open(self.config_file_path, 'r') as file:
                self._config_data = yaml.safe_load(file)
            self.logger.info(f"Configuration loaded from: {self.config_file_path}")
            return self._config_data
        except FileNotFoundError:
            self.logger.error(f"Config file not found: {self.config_file_path}")
            raise
        except yaml.YAMLError as e:
            self.logger.error(f"Error parsing YAML config: {e}")
            raise

    def get_config(self) -> Dict[str, Any]:
        """Get loaded configuration data."""
        if self._config_data is None:
            self.load_config()
        return self._config_data

    def get_browser_config(self) -> Dict[str, Any]:
        """Get browser configuration section."""
        config = self.get_config()
        return config.get('browser', {})

    def get_environment_config(self, env_name: str) -> Dict[str, Any]:
        """Get configuration for a specific environment."""
        config = self.get_config()
        environments = config.get('environments', {})

        if env_name not in environments:
            available_envs = list(environments.keys())
            raise ValueError(f"Environment '{env_name}' not found. Available: {available_envs}")

        return environments[env_name]

    def get_test_settings(self) -> Dict[str, Any]:
        """Get test execution settings."""
        config = self.get_config()
        return config.get('test_settings', {})

    def get_reporting_config(self) -> Dict[str, Any]:
        """Get reporting configuration."""
        config = self.get_config()
        return config.get('reporting', {})

    def get_logging_config(self) -> Dict[str, Any]:
        """Get logging configuration."""
        config = self.get_config()
        return config.get('logging', {})

    def get_base_url(self, env_name: str) -> str:
        """Get base URL for a specific environment."""
        env_config = self.get_environment_config(env_name)
        return env_config.get('base_url', '')

    def get_api_url(self, env_name: str) -> str:
        """Get API URL for a specific environment."""
        env_config = self.get_environment_config(env_name)
        return env_config.get('api_url', '')

    def get_database_url(self, env_name: str) -> str:
        """Get database URL for a specific environment."""
        env_config = self.get_environment_config(env_name)
        return env_config.get('database_url', '')

    def get_timeout_config(self) -> Dict[str, int]:
        """Get timeout configuration for browser operations."""
        browser_config = self.get_browser_config()
        return browser_config.get('timeout', {
            'implicit': 10,
            'explicit': 30,
            'page_load': 60
        })

    def get_browser_options(self) -> Dict[str, Any]:
        """Get browser options configuration."""
        browser_config = self.get_browser_config()
        return {
            'default': browser_config.get('default', 'chrome'),
            'headless': browser_config.get('headless', False),
            'window_size': browser_config.get('window_size', '1920,1080')
        }

    def is_parallel_execution_enabled(self) -> bool:
        """Check if parallel test execution is enabled."""
        test_settings = self.get_test_settings()
        return test_settings.get('parallel_execution', False)

    def get_max_workers(self) -> int:
        """Get maximum number of workers for parallel execution."""
        test_settings = self.get_test_settings()
        return test_settings.get('max_workers', 4)

    def get_retry_count(self) -> int:
        """Get test retry count."""
        test_settings = self.get_test_settings()
        return test_settings.get('retry_count', 2)

    def is_screenshot_on_failure_enabled(self) -> bool:
        """Check if screenshot on failure is enabled."""
        test_settings = self.get_test_settings()
        return test_settings.get('screenshot_on_failure', True)

    def is_video_recording_enabled(self) -> bool:
        """Check if video recording is enabled."""
        test_settings = self.get_test_settings()
        return test_settings.get('video_recording', False)

    def update_config(self, key_path: str, value: Any) -> None:
        """Update configuration value using dot notation key path."""
        if self._config_data is None:
            self.load_config()

        keys = key_path.split('.')
        current_dict = self._config_data

        # Navigate to the parent dictionary
        for key in keys[:-1]:
            if key not in current_dict:
                current_dict[key] = {}
            current_dict = current_dict[key]

        # Set the value
        current_dict[keys[-1]] = value
        self.logger.info(f"Updated config: {key_path} = {value}")

    def save_config(self, output_path: Optional[str] = None) -> None:
        """Save current configuration to file."""
        if output_path is None:
            output_path = self.config_file_path

        try:
            with open(output_path, 'w') as file:
                yaml.dump(self._config_data, file, default_flow_style=False, indent=2)
            self.logger.info(f"Configuration saved to: {output_path}")
        except Exception as e:
            self.logger.error(f"Error saving config: {e}")
            raise

    def export_config_as_json(self, output_path: str) -> None:
        """Export configuration as JSON file."""
        try:
            with open(output_path, 'w') as file:
                json.dump(self._config_data, file, indent=2)
            self.logger.info(f"Configuration exported as JSON: {output_path}")
        except Exception as e:
            self.logger.error(f"Error exporting config as JSON: {e}")
            raise

    def validate_config(self) -> bool:
        """Validate that required configuration sections exist."""
        config = self.get_config()
        required_sections = ['browser', 'environments', 'test_settings']

        missing_sections = []
        for section in required_sections:
            if section not in config:
                missing_sections.append(section)

        if missing_sections:
            self.logger.error(f"Missing required config sections: {missing_sections}")
            return False

        # Validate that at least one environment exists
        environments = config.get('environments', {})
        if not environments:
            self.logger.error("No environments configured")
            return False

        self.logger.info("Configuration validation passed")
        return True

    @staticmethod
    def merge_configs(base_config: Dict[str, Any], override_config: Dict[str, Any]) -> Dict[str, Any]:
        """Merge two configuration dictionaries."""
        merged = base_config.copy()

        for key, value in override_config.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key] = ConfigHelper.merge_configs(merged[key], value)
            else:
                merged[key] = value

        return merged


# Convenience function for global config access
_config_helper_instance = None


def get_config_helper() -> ConfigHelper:
    """Get singleton instance of ConfigHelper."""
    global _config_helper_instance
    if _config_helper_instance is None:
        _config_helper_instance = ConfigHelper()
    return _config_helper_instance


def get_config() -> Dict[str, Any]:
    """Get configuration dictionary."""
    return get_config_helper().get_config()


def get_base_url(env_name: str = 'dev') -> str:
    """Get base URL for environment."""
    return get_config_helper().get_base_url(env_name)


def get_browser_config() -> Dict[str, Any]:
    """Get browser configuration."""
    return get_config_helper().get_browser_config()