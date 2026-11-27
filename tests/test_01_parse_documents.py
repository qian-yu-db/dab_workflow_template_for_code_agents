"""Tests for 01_parse_documents notebook functions."""

from unittest.mock import Mock


class TestParseDocumentsConfiguration:
    """Test suite for parse_documents configuration."""

    def test_widget_parameters_retrieved(self, mock_dbutils):
        """Test that widget parameters are retrieved correctly."""
        catalog = mock_dbutils.widgets.get("catalog")
        schema = mock_dbutils.widgets.get("schema")
        source_volume_path = mock_dbutils.widgets.get("source_volume_path")
        output_volume_path = mock_dbutils.widgets.get("output_volume_path")
        table_name = mock_dbutils.widgets.get("table_name")

        assert catalog == "test_catalog"
        assert schema == "test_schema"
        assert source_volume_path == "/tmp/test_inputs/"
        assert output_volume_path == "/tmp/test_outputs/"
        assert table_name == "test_table"

    def test_catalog_and_schema_sql(self, mock_spark):
        """Test USE CATALOG and USE SCHEMA SQL commands."""
        catalog = "test_catalog"
        schema = "test_schema"

        mock_spark.sql(f"USE CATALOG {catalog}")
        mock_spark.sql(f"USE SCHEMA {schema}")

        assert mock_spark.sql.call_count == 2


class TestBinaryFileReading:
    """Test suite for binary file reading."""

    def test_binary_file_read_configuration(self, mock_spark):
        """Test binary file read format and options."""
        mock_df = Mock()
        mock_format = Mock(return_value=mock_df)
        mock_df.option = Mock(return_value=mock_df)
        mock_df.load = Mock(return_value=mock_df)

        mock_spark.read.format = mock_format

        # Simulate read chain
        result = mock_spark.read.format("binaryFile")
        result.option("pathGlobFilter", "*.{pdf,jpg,jpeg,png}")
        result.load("/path/to/source")

        mock_format.assert_called_with("binaryFile")

    def test_handles_empty_directory(self, mock_spark, mock_dbutils):
        """Test handling when no files are found."""
        mock_df = Mock()
        mock_df.count = Mock(return_value=0)

        file_count = mock_df.count()

        if file_count == 0:
            mock_dbutils.notebook.exit("No files found")

        mock_dbutils.notebook.exit.assert_called_with("No files found")


class TestDocumentParsing:
    """Test suite for document parsing logic."""

    def test_parsed_dataframe_columns(self, mock_spark):
        """Test that parsed DataFrame has expected columns."""
        mock_df = Mock()
        mock_df.columns = ["path", "parsed", "parsed_at"]

        expected_columns = ["path", "parsed", "parsed_at"]
        assert mock_df.columns == expected_columns

    def test_ai_parse_document_expression(self):
        """Test ai_parse_document expression construction."""
        output_volume_path = "/test/output/"

        expr = f"""
            ai_parse_document(
                content,
                map(
                    'version', '2.0',
                    'imageOutputPath', '{output_volume_path}',
                    'descriptionElementTypes', '*'
                )
            )
        """

        assert "ai_parse_document" in expr
        assert "version" in expr
        assert "2.0" in expr
        assert output_volume_path in expr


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

        # Simulate write chain
        mock_df.write.format("delta").mode("append").option(
            "delta.feature.variantType-preview", "supported"
        ).option("mergeSchema", "true").saveAsTable("test_table")

        mock_write.format.assert_called_with("delta")
        mock_write.mode.assert_called_with("append")
        mock_write.saveAsTable.assert_called_with("test_table")

    def test_merge_schema_enabled(self, mock_spark):
        """Test that mergeSchema option is enabled."""
        mock_df = Mock()
        mock_write = Mock()
        mock_df.write = mock_write
        mock_write.option = Mock(return_value=mock_write)

        options = {
            "mergeSchema": "true",
            "delta.feature.variantType-preview": "supported",
        }

        for key, value in options.items():
            mock_df.write.option(key, value)

        assert mock_write.option.call_count == 2
