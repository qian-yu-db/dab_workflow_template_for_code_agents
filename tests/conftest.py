"""Shared pytest fixtures for Databricks notebook testing."""

from unittest.mock import Mock

import pytest


@pytest.fixture
def mock_spark():
    """Mock Spark session for testing."""
    spark = Mock()
    spark.sql = Mock()
    spark.table = Mock()
    spark.read = Mock()
    spark.createDataFrame = Mock()
    return spark


@pytest.fixture
def mock_dbutils():
    """Mock Databricks dbutils for testing."""
    dbutils = Mock()

    # Mock widgets
    dbutils.widgets = Mock()
    dbutils.widgets.text = Mock()
    dbutils.widgets.dropdown = Mock()
    dbutils.widgets.get = Mock(
        side_effect=lambda key: {
            "catalog": "test_catalog",
            "schema": "test_schema",
            "output_volume_path": "/tmp/test_outputs/",
            "clean_pipeline_tables": "No",
            "raw_table_name": "parsed_documents_raw",
            "content_table_name": "parsed_documents_content",
            "structured_table_name": "parsed_documents_structured",
            "checkpoint_base_path": "checkpoints/test",
            "source_volume_path": "/tmp/test_inputs/",
            "table_name": "test_table",
            "source_table_name": "source_table",
        }.get(key, "default_value")
    )

    # Mock notebook
    dbutils.notebook = Mock()
    dbutils.notebook.exit = Mock()

    # Mock fs
    dbutils.fs = Mock()
    dbutils.fs.ls = Mock(return_value=[])

    # Mock secrets
    dbutils.secrets = Mock()
    dbutils.secrets.get = Mock(return_value="test_secret")

    return dbutils


@pytest.fixture
def temp_directory(tmp_path):
    """Create a temporary directory for testing file operations."""
    return tmp_path
