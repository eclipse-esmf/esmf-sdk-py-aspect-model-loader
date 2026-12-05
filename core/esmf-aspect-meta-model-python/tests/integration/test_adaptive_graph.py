import pytest

from esmf_aspect_meta_model_python.adaptive_graph import AdaptiveGraph


class TestAdaptiveGraphIntegration:
    """Integration tests for SAMM version validation during parsing."""

    def test_mismatch_from_file(self, tmp_path):
        file_path = tmp_path / "bad_version.ttl"
        file_path.write_text("""@prefix samm: <urn:samm:org.eclipse.esmf.samm:aspect:9.9.9#> .
            samm:Aspect a samm:Aspect .""")
        graph = AdaptiveGraph(samm_version="1.0.0")

        with pytest.raises(ValueError, match="SAMM version mismatch.*expected version 1.0.0"):
            graph.parse(source=file_path, format="ttl")
        assert len(graph) == 0

    @pytest.mark.parametrize("as_bytes", [False, True])
    def test_mismatch_from_data(self, as_bytes):
        data = """@prefix samm: <urn:samm:org.eclipse.esmf.samm:aspect:2.0.0#> .
            samm:Aspect a samm:Aspect ."""
        graph = AdaptiveGraph(samm_version="1.0.0")

        with pytest.raises(ValueError, match="SAMM version mismatch.*expected version 1.0.0"):
            graph.parse(data=data.encode() if as_bytes else data, format="ttl")
        assert len(graph) == 0

    def test_version_match(self, tmp_path):
        file_path = tmp_path / "good_version.ttl"
        file_path.write_text("""@prefix samm: <urn:samm:org.eclipse.esmf.samm:aspect:1.0.0#> .
            samm:Aspect a samm:Aspect .""")
        graph = AdaptiveGraph(samm_version="1.0.0")
        graph.parse(source=file_path, format="ttl")

        assert len(graph) == 1
