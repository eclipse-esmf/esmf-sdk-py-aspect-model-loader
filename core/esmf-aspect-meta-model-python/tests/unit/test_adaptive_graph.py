#  Copyright (c) 2023 Robert Bosch Manufacturing Solutions GmbH
#
#  See the AUTHORS file(s) distributed with this work for additional
#  information regarding authorship.
#
#  This Source Code Form is subject to the terms of the Mozilla Public
#  License, v. 2.0. If a copy of the MPL was not distributed with this
#  file, You can obtain one at https://mozilla.org/MPL/2.0/.
#
#   SPDX-License-Identifier: MPL-2.0

import pathlib

from unittest import mock

import pytest

from rdflib import Graph

from esmf_aspect_meta_model_python.adaptive_graph import AdaptiveGraph
from esmf_aspect_meta_model_python.constants import SAMM_VERSION


@pytest.fixture
def graph():
    return AdaptiveGraph(samm_version="1.0.0")


class TestAdaptiveGraph:
    """Tests for AdaptiveGraph."""

    def test__initialization_sets_samm_version(self):
        """Verifies the SAMM version is set correctly during initialization."""
        graph = AdaptiveGraph(samm_version="2.0.0")

        assert graph._samm_version == "2.0.0"

    def test_set_samm_version(self):
        """Verifies set_samm_version updates the internal SAMM version string."""
        graph = AdaptiveGraph(samm_version="1.0.0")
        graph.set_samm_version("2.0.0")

        assert graph._samm_version == "2.0.0"


class TestParse:
    """Tests for AdaptiveGraph.parse."""

    @pytest.mark.parametrize(
        "source,data",
        [
            (None, None),  # Neither provided
            (pathlib.Path("file.ttl"), "data_content"),  # Both provided
        ],
    )
    def test_error_invalid_args(self, graph, source, data):
        """Verifies ValueError is raised when neither or both source and data are provided."""
        with pytest.raises(ValueError, match="Either 'source' or 'data' must be provided."):
            graph.parse(source=source, data=data)

    def test_default_samm_version(self):
        """Verifies the default SAMM version matches the global SAMM_VERSION constant."""
        assert AdaptiveGraph()._samm_version == SAMM_VERSION

    @pytest.mark.parametrize("source_type", [str, pathlib.Path])
    @mock.patch("esmf_aspect_meta_model_python.utils.has_version_mismatch_from_input", return_value=False)
    @mock.patch("rdflib.Graph.parse")
    def test_version_match(self, mock_parse, mock_version_check, graph, source_type):
        """Verifies rdflib.Graph.parse is called when versions match."""
        source = source_type("file.ttl")
        result = graph.parse(source=source)

        assert result is graph
        mock_version_check.assert_called_once_with(pathlib.Path("file.ttl"), samm_version="1.0.0")
        mock_parse.assert_called_once_with(source=pathlib.Path("file.ttl"), data=None)

    @mock.patch("pathlib.Path")
    @mock.patch("esmf_aspect_meta_model_python.utils.has_version_mismatch_from_input", return_value=False)
    @mock.patch("rdflib.Graph.parse")
    def test_version_match_source_str(self, mock_parse, mock_version_check, mock_path):
        """Verifies a string source is coerced to pathlib.Path before version checking and parsing."""
        graph = AdaptiveGraph(samm_version="1.0.0")
        source = "file.ttl"
        result = graph.parse(source=source)

        assert result is graph
        mock_path.assert_called_once_with("file.ttl")
        mock_version_check.assert_called_once_with(mock_path.return_value, samm_version="1.0.0")
        mock_parse.assert_called_once_with(source=mock_path.return_value, data=None)

    @pytest.mark.parametrize("input_kind", ["file", "data", "bytes"])
    @mock.patch("esmf_aspect_meta_model_python.utils.has_version_mismatch_from_input", return_value=True)
    @mock.patch("rdflib.Graph.parse")
    def test_version_mismatch(self, mock_parse, mock_mismatch, graph, tmp_path, input_kind):
        """A mismatch is rejected before parsing into the graph."""
        if input_kind == "file":
            input_source = tmp_path / "data.ttl"
            kwargs = {"source": input_source}
        else:
            input_source = "original ttl data"
            if input_kind == "bytes":
                input_source = input_source.encode()
            kwargs = {"data": input_source}

        with pytest.raises(ValueError, match="SAMM version mismatch.*expected version 1.0.0"):
            graph.parse(**kwargs)

        mock_mismatch.assert_called_once_with(input_source, samm_version="1.0.0")
        mock_parse.assert_not_called()


@pytest.mark.parametrize(
    ("operation", "operation_name"),
    [
        ("add", "addition"),
        ("sub", "subtraction"),
        ("mul", "multiplication"),
    ],
)
class TestOperatorOverloads:
    """Tests for AdaptiveGraph operator overloads (__add__, __sub__, __mul__)."""

    def test_same_version(self, operation, operation_name, graph):
        """Verifies the SAMM version is propagated to the result when both operands share the same version."""
        g2 = AdaptiveGraph(samm_version="1.0.0")
        with mock.patch(f"rdflib.Graph.__{operation}__", return_value=g2):
            result = getattr(graph, f"__{operation}__")(g2)

        assert isinstance(result, AdaptiveGraph)
        assert result._samm_version == "1.0.0"

    def test_add_version_conflict(self, operation, operation_name, graph):
        """Verifies ValueError is raised when the two AdaptiveGraph operands have different SAMM versions."""
        g2 = AdaptiveGraph(samm_version="2.0.0")
        with mock.patch(f"rdflib.Graph.__{operation}__", return_value=g2):
            with pytest.raises(ValueError, match=f"SAMM version mismatch during {operation_name}."):
                getattr(graph, f"__{operation}__")(g2)

    def test_with_standard_graph(self, operation, operation_name, graph):
        """Verifies SAMM version is still propagated when the right operand is a plain rdflib.Graph."""
        g2 = Graph()
        with mock.patch(f"rdflib.Graph.__{operation}__", return_value=graph):
            result = getattr(graph, f"__{operation}__")(g2)

        assert isinstance(result, AdaptiveGraph)
        assert result._samm_version == "1.0.0"

    def test_result_not_adaptive_graph(self, operation, operation_name, graph):
        """Verifies a non-AdaptiveGraph result is returned unchanged without SAMM version injection."""
        g2 = mock.MagicMock(spec=Graph)
        with mock.patch(f"rdflib.Graph.__{operation}__", return_value=g2):
            result = getattr(graph, f"__{operation}__")(g2)

        assert result is g2
        assert not hasattr(result, "_samm_version")
