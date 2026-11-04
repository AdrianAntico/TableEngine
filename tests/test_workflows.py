from tableengine.workflows import run

def test_clinic_workflow_preserves_scientific_meaning(tmp_path):
    receipt = run(tmp_path / 'clinic')
    assert receipt['supplied_zero_type'] == 'integer'
    assert receipt['calculated_zero_type'] == 'number'
    assert receipt['total_raw'] == '10'
    assert receipt['missing_preserved'] is True
    assert receipt['interactive_owner'] == 'ShinyCapabilities'
    assert receipt['browser_rendered'] is False
    assert receipt['hierarchy_nodes'] >= 1
