import tableengine as ti

def test_public_studio_discovery_names_general_owner_entry():
    info=ti.studio_capabilities()
    assert ti.engine_capabilities()['studio']==info
    assert info['r_entry']=='sc_pivot_studio(document, save_path, adapter_root, dimensions, measure_catalog)'
    assert info['r_source']=='pivot-host.R'
    assert info['r_records_entry']=='sc_records_studio(document, save_path, adapter_root)'
    assert info['r_records_source']=='sc-owned-studio/records.R'
    assert 'records_grouped_mode' in info['native_r_features']
    assert 'records_source_cell_edit' in info['native_r_features']
    assert 'sc_table_studio' not in info['r_entry']
    assert 'pending' in info['availability']
