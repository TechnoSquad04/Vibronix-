from processing.machinery import bearing_frequencies

def test_bearing_formulae():
    values = bearing_frequencies(1800, 8, 8, 40, 0)
    assert values["BPFO"] == 96.0
    assert values["BPFI"] == 144.0
    assert values["FTF"] == 12.0

