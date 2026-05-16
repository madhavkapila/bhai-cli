"""Tests for bhai_cli.tools."""

import os
from pathlib import Path

import pytest

from bhai_cli.tools.codebase import codebase_context
from bhai_cli.tools.search import web_search


class TestCodebaseContext:
    """Test the codebase_context tool."""

    def test_nonexistent_path(self):
        result = codebase_context("/nonexistent/path/that/doesnt/exist")
        assert "[ERROR]" in result

    def test_scan_directory(self, tmp_path):
        # Create test structure
        (tmp_path / "main.py").write_text("def hello():\n    print('hi')\n")
        (tmp_path / "utils.py").write_text("class Helper:\n    def run(self):\n        pass\n")
        sub = tmp_path / "sub"
        sub.mkdir()
        (sub / "module.py").write_text("async def fetch():\n    pass\n")

        result = codebase_context(str(tmp_path), include_content=False, max_depth=2)
        assert "main.py" in result
        assert "utils.py" in result
        assert "module.py" in result
        assert "def hello" in result
        assert "class Helper" in result

    def test_scan_single_file(self, tmp_path):
        f = tmp_path / "test.py"
        f.write_text("def foo(x, y):\n    return x + y\n")

        result = codebase_context(str(f), include_content=False)
        assert "test.py" in result
        assert "def foo" in result

    def test_include_content(self, tmp_path):
        f = tmp_path / "readme.txt"
        f.write_text("Hello World")

        result = codebase_context(str(f), include_content=True)
        assert "Hello World" in result


class TestWebSearch:
    """Test the web_search tool (may need network)."""

    def test_empty_query(self):
        # Should not crash
        result = web_search("")
        assert isinstance(result, str)


class TestToolSchemas:
    """Test that tool schemas are valid."""

    def test_schemas_structure(self):
        from bhai_cli.tools import TOOL_SCHEMAS

        assert len(TOOL_SCHEMAS) == 7
        for schema in TOOL_SCHEMAS:
            assert schema["type"] == "function"
            assert "function" in schema
            assert "name" in schema["function"]
            assert "description" in schema["function"]
            assert "parameters" in schema["function"]

    def test_dispatch_map(self):
        from bhai_cli.tools import TOOL_DISPATCH

        assert "execute_bash" in TOOL_DISPATCH
        assert "web_search" in TOOL_DISPATCH
        assert "codebase_context" in TOOL_DISPATCH
