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
from pathlib import Path

import pytest

from esmf_aspect_meta_model_python import SAMMGraph

ASPECT_MODELS_DIR = (
    Path.cwd() / "tests/integration/aspect_model_loader/resources/org.eclipse.esmf.test.general_with_invalid_versions"
)

ASPECT_MODELS_V2_2_0 = ASPECT_MODELS_DIR / "2.2.0"


def test_mismatched_dependency():
    file_path = ASPECT_MODELS_V2_2_0 / "AspectWithReferences.ttl"
    samm_graph = SAMMGraph()
    samm_graph.parse(file_path)

    with pytest.raises(ValueError, match="SAMM version mismatch"):
        samm_graph.load_aspect_model()


def test_mixed_versions_in_data():
    data = """
        #
        # Copyright (c) 2023 Robert Bosch Manufacturing Solutions GmbH, Germany. All rights reserved.
        #
        
        @prefix : <urn:samm:org.eclipse.esmf.test.general_with_references:2.2.0#> .
        @prefix samm: <urn:samm:org.eclipse.esmf.samm:meta-model:2.2.0#> .
        @prefix samm-c: <urn:samm:org.eclipse.esmf.samm:characteristic:2.2.0#> .
        @prefix xsd:    <http://www.w3.org/2001/XMLSchema#> .
        
        :testProperty a samm:Property ;
           samm:characteristic :TestEnumeration ;
           samm:preferredName "Test Enumeration"@en ;
           samm:description "This is a test for enumeration."@en ;
           samm:exampleValue "unit:hectopascal"^^samm:curie . 
        
        :TestEnumeration a samm-c:Enumeration ;
           samm:preferredName "Test Enumeration"@en ;
           samm:description "This is a test for enumeration."@en ;
           samm:dataType samm:curie ;
           samm-c:values ( "unit:hectopascal"^^samm:curie "unit:gram"^^samm:curie ) .
           
        #
        # Copyright (c) 2023 Robert Bosch Manufacturing Solutions GmbH, Germany. All rights reserved.
        #
        
        @prefix : <urn:samm:org.eclipse.esmf.test.general_with_references:2.2.0#> .
        @prefix samm: <urn:samm:org.eclipse.esmf.samm:meta-model:2.1.0#> .
        @prefix samm-c: <urn:samm:org.eclipse.esmf.samm:characteristic:2.2.0#> .
        @prefix xsd:    <http://www.w3.org/2001/XMLSchema#> .
        
        :AspectWithEarlierSubmodelVersionReferences a samm:Aspect ;
            samm:preferredName "Aspect with references"@en ;
            samm:description "Test aspect with references from different files."@en ;
            samm:properties ( :testProperty ) ;
            samm:operations ( ) .
    """  # noqa W293 W291 trailing whitespace

    samm_graph = SAMMGraph()
    with pytest.raises(ValueError, match="SAMM version mismatch"):
        samm_graph.parse(data)
