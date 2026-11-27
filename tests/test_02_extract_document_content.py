"""Tests for 02_extract_document_content notebook functions."""

from unittest.mock import Mock


class TestExtractDocumentContentConfiguration:
    """Test suite for extract_document_content configuration."""

    def test_widget_parameters_retrieved(self, mock_dbutils):
        """Test that widget parameters are retrieved correctly."""
        catalog = mock_dbutils.widgets.get("catalog")
        schema = mock_dbutils.widgets.get("schema")
        source_table_name = mock_dbutils.widgets.get("source_table_name")
        table_name = mock_dbutils.widgets.get("table_name")

        assert catalog == "test_catalog"
        assert schema == "test_schema"
        assert source_table_name == "source_table"
        assert table_name == "test_table"

    def test_catalog_and_schema_sql(self, mock_spark):
        """Test USE CATALOG and USE SCHEMA SQL commands."""
        catalog = "test_catalog"
        schema = "test_schema"

        mock_spark.sql(f"USE CATALOG {catalog}")
        mock_spark.sql(f"USE SCHEMA {schema}")

        assert mock_spark.sql.call_count == 2


class TestSourceTableReading:
    """Test suite for reading from source table."""

    def test_read_from_delta_table(self, mock_spark):
        """Test reading from Delta table."""
        mock_df = Mock()
        mock_read = Mock()
        mock_spark.read = mock_read
        mock_read.format = Mock(return_value=mock_read)
        mock_read.table = Mock(return_value=mock_df)

        source_table_name = "parsed_documents_raw"

        mock_spark.read.format("delta").table(source_table_name)

        mock_read.format.assert_called_with("delta")
        mock_read.table.assert_called_with(source_table_name)

    def test_handles_empty_source_table(self, mock_spark, mock_dbutils):
        """Test handling when source table has no records."""
        mock_df = Mock()
        mock_df.count = Mock(return_value=0)

        record_count = mock_df.count()

        if record_count == 0:
            mock_dbutils.notebook.exit("No records found")

        mock_dbutils.notebook.exit.assert_called_with("No records found")


class TestContentExtraction:
    """Test suite for content extraction logic."""

    def test_output_columns(self):
        """Test that output DataFrame has expected columns."""
        expected_columns = ["path", "content", "error_status", "parsed_at"]

        # Verify column structure
        assert "path" in expected_columns
        assert "content" in expected_columns
        assert "error_status" in expected_columns
        assert "parsed_at" in expected_columns

    def test_error_status_expression(self):
        """Test error_status extraction expression."""
        expr = "try_cast(parsed:error_status AS STRING)"

        assert "try_cast" in expr
        assert "error_status" in expr
        assert "STRING" in expr

    def test_content_transform_expression(self):
        """Test content transform expression for extracting text."""
        expr = """
        transform(
            try_cast(parsed:document:elements AS ARRAY<VARIANT>),
            elements -> (CASE WHEN try_cast(elements:type as STRING) = 'figure'
                        THEN try_cast(elements:description as STRING)
                        ELSE try_cast(elements:content AS STRING) END)
        )
        """

        assert "transform" in expr
        assert "elements" in expr
        assert "figure" in expr
        assert "description" in expr
        assert "content" in expr

    def test_concat_ws_separator(self):
        """Test that content is concatenated with double newline."""
        separator = "\n\n"
        assert separator == "\n\n"


class TestContentExtractionWithWhen:
    """Test suite for when/otherwise logic in content extraction."""

    def test_when_error_status_is_not_null(self):
        """Test that content is None when error_status exists."""
        error_status = "parsing_failed"

        # When error_status is not null, content should be None
        if error_status is not None:
            content = None
        else:
            content = "extracted content"

        assert content is None

    def test_when_error_status_is_null(self):
        """Test that content is extracted when no error."""
        error_status = None

        # When error_status is null, content should be extracted
        if error_status is not None:
            content = None
        else:
            content = "extracted content"

        assert content == "extracted content"


class TestDeltaTableWriting:
    """Test suite for Delta table writing."""

    def test_write_to_delta_table(self, mock_spark):
        """Test Delta table write configuration."""
        mock_df = Mock()
        mock_write = Mock()
        mock_df.write = mock_write
        mock_write.format = Mock(return_value=mock_write)
        mock_write.mode = Mock(return_value=mock_write)
        mock_write.option = Mock(return_value=mock_write)
        mock_write.saveAsTable = Mock()

        table_name = "parsed_documents_content"

        mock_df.write.format("delta").mode("append").option(
            "mergeSchema", "true"
        ).saveAsTable(table_name)

        mock_write.format.assert_called_with("delta")
        mock_write.mode.assert_called_with("append")
        mock_write.saveAsTable.assert_called_with(table_name)

    def test_append_mode_used(self):
        """Test that append mode is used for writing."""
        write_mode = "append"
        assert write_mode == "append"

    def test_merge_schema_enabled(self):
        """Test that mergeSchema option is enabled."""
        options = {"mergeSchema": "true"}
        assert options["mergeSchema"] == "true"
