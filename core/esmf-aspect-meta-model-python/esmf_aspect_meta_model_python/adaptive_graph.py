import pathlib

from typing import Optional, Union

from rdflib import Graph

from esmf_aspect_meta_model_python import utils
from esmf_aspect_meta_model_python.constants import SAMM_VERSION


class AdaptiveGraph(Graph):
    """An RDF graph that validates the SAMM version of its input."""

    def __init__(self, samm_version: str = SAMM_VERSION, *args, **kwargs) -> None:
        """Initialize the graph with the expected SAMM version."""
        super().__init__(*args, **kwargs)

        self._samm_version = samm_version

    def set_samm_version(self, samm_version: str) -> None:
        """Set the SAMM version for this graph."""
        self._samm_version = samm_version

    def parse(  # type: ignore[override]
        self,
        *,
        source: Optional[str | pathlib.Path] = None,
        data: Optional[str | bytes] = None,
        **kwargs,
    ) -> "AdaptiveGraph":
        """
        Parse input into this graph after validating its SAMM version.

        Args:
            source: Path to the TTL file as pathlib.Path or str.
            data: RDF content as string or bytes.
            **kwargs: Additional arguments passed to rdflib.Graph.parse().

        Returns:
            self (AdaptiveGraph): The current graph instance with parsed data.

        Raises:
            ValueError: If the input arguments are invalid or the SAMM version does not match.
        """
        if (source is None) == (data is None):
            raise ValueError("Either 'source' or 'data' must be provided.")

        if source is not None:
            input_source = source = pathlib.Path(source)
        else:
            input_source = data  # type: ignore[assignment]

        if utils.has_version_mismatch_from_input(input_source, samm_version=self._samm_version):
            location = str(source) if source is not None else "provided data"
            raise ValueError(f"SAMM version mismatch in {location}; expected version {self._samm_version}.")

        super().parse(source=source, data=data, **kwargs)

        return self

    def __add__(self, other: Union["Graph", "AdaptiveGraph"]) -> "AdaptiveGraph":
        """Override addition to propagate SAMM version to the resulting graph."""
        retval = super().__add__(other)

        if isinstance(retval, AdaptiveGraph):
            if isinstance(other, AdaptiveGraph) and other._samm_version != self._samm_version:
                raise ValueError("SAMM version mismatch during addition.")

            retval.set_samm_version(self._samm_version)

        return retval  # type: ignore[return-value]

    def __sub__(self, other: Union["Graph", "AdaptiveGraph"]) -> "AdaptiveGraph":
        """Override subtraction to propagate SAMM version to the resulting graph."""
        retval = super().__sub__(other)

        if isinstance(retval, AdaptiveGraph):
            if isinstance(other, AdaptiveGraph) and other._samm_version != self._samm_version:
                raise ValueError("SAMM version mismatch during subtraction.")

            retval.set_samm_version(self._samm_version)

        return retval  # type: ignore[return-value]

    def __mul__(self, other: Union["Graph", "AdaptiveGraph"]) -> "AdaptiveGraph":
        """Override multiplication to propagate SAMM version to the resulting graph."""
        retval = super().__mul__(other)

        if isinstance(retval, AdaptiveGraph):
            if isinstance(other, AdaptiveGraph) and other._samm_version != self._samm_version:
                raise ValueError("SAMM version mismatch during multiplication.")

            retval.set_samm_version(self._samm_version)

        return retval  # type: ignore[return-value]
