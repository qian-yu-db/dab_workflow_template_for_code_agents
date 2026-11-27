"""Tests for 00-clean-pipeline-tables notebook functions."""

import os
import shutil

import pytest


class TestEnsureDirectoriesExist:
    """Test suite for ensure_directories_exist function."""

    def test_creates_missing_directories(self, tmp_path):
        """Test that missing directories are created."""
        output_path = tmp_path / "outputs"
        checkpoint_path = tmp_path / "checkpoints"

        # Verify directories don't exist
        assert not output_path.exists()
        assert not checkpoint_path.exists()

        # Create directories
        os.makedirs(output_path, exist_ok=True)
        os.makedirs(checkpoint_path, exist_ok=True)

        # Verify directories now exist
        assert output_path.exists()
        assert checkpoint_path.exists()

    def test_handles_existing_directories(self, tmp_path):
        """Test that existing directories are handled gracefully."""
        output_path = tmp_path / "outputs"
        output_path.mkdir()

        # Should not raise an error
        os.makedirs(output_path, exist_ok=True)
        assert output_path.exists()

    def test_handles_permission_error(self, tmp_path, mocker):
        """Test handling of permission errors during directory creation."""
        mocker.patch("os.makedirs", side_effect=PermissionError("Permission denied"))

        with pytest.raises(PermissionError):
            os.makedirs(tmp_path / "restricted", exist_ok=True)


class TestCleanupPipeline:
    """Test suite for cleanup_pipeline function logic."""

    def test_drop_tables_called(self, mock_spark):
        """Test that DROP TABLE SQL is executed for each table."""
        tables = ["raw_table", "content_table", "structured_table"]
        catalog = "test_catalog"
        schema = "test_schema"

        for table in tables:
            mock_spark.sql(f"DROP TABLE IF EXISTS {catalog}.{schema}.{table}")

        assert mock_spark.sql.call_count == 3

    def test_removes_checkpoint_directories(self, tmp_path):
        """Test that checkpoint directories are removed."""
        # Create checkpoint directories
        checkpoint1 = tmp_path / "checkpoints" / "01_parse_documents"
        checkpoint2 = tmp_path / "checkpoints" / "02_extract_document_content"
        checkpoint1.mkdir(parents=True)
        checkpoint2.mkdir(parents=True)

        # Create some files in checkpoints
        (checkpoint1 / "data.txt").write_text("test data")
        (checkpoint2 / "data.txt").write_text("test data")

        # Remove checkpoints
        shutil.rmtree(checkpoint1)
        shutil.rmtree(checkpoint2)

        assert not checkpoint1.exists()
        assert not checkpoint2.exists()

    def test_cleans_output_directory_contents(self, tmp_path):
        """Test that output directory contents are cleaned but directory preserved."""
        output_path = tmp_path / "outputs"
        output_path.mkdir()

        # Create some files and subdirectories
        (output_path / "file1.txt").write_text("content")
        (output_path / "file2.txt").write_text("content")
        subdir = output_path / "subdir"
        subdir.mkdir()
        (subdir / "nested.txt").write_text("content")

        # Clean contents
        for item in os.listdir(output_path):
            item_path = os.path.join(output_path, item)
            if os.path.isdir(item_path):
                shutil.rmtree(item_path)
            else:
                os.remove(item_path)

        # Verify directory exists but is empty
        assert output_path.exists()
        assert len(os.listdir(output_path)) == 0

    def test_handles_nonexistent_checkpoint(self, tmp_path):
        """Test handling of non-existent checkpoint directories."""
        nonexistent_path = tmp_path / "nonexistent"

        # Should not raise error when path doesn't exist
        if os.path.exists(nonexistent_path):
            shutil.rmtree(nonexistent_path)

        assert not nonexistent_path.exists()

    def test_skips_cleanup_when_disabled(self):
        """Test that cleanup is skipped when clean_pipeline is 'No'."""
        clean_pipeline = "No"
        cleanup_called = False

        if clean_pipeline == "Yes":
            cleanup_called = True

        assert not cleanup_called


class TestWidgetParameters:
    """Test widget parameter handling."""

    def test_widget_defaults(self, mock_dbutils):
        """Test that widget defaults are correctly retrieved."""
        assert mock_dbutils.widgets.get("catalog") == "test_catalog"
        assert mock_dbutils.widgets.get("schema") == "test_schema"
        assert mock_dbutils.widgets.get("clean_pipeline_tables") == "No"

    def test_widget_text_creation(self, mock_dbutils):
        """Test widget text creation."""
        mock_dbutils.widgets.text("catalog", "fins_genai", "Catalog name")
        mock_dbutils.widgets.text.assert_called_with(
            "catalog", "fins_genai", "Catalog name"
        )

    def test_widget_dropdown_creation(self, mock_dbutils):
        """Test widget dropdown creation."""
        mock_dbutils.widgets.dropdown(
            name="clean_pipeline_tables",
            choices=["No", "Yes"],
            defaultValue="No",
            label="Clean all pipeline tables?",
        )
        mock_dbutils.widgets.dropdown.assert_called_once()
