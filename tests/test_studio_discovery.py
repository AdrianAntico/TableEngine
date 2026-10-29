import tableintelligence as ti

def test_public_studio_discovery_names_general_owner_entry():
    info=ti.studio_capabilities()
    assert ti.capabilities()['studio']==info
    assert info['r_entry']=='sc_table_studio(document, save_path, adapter_root)'
    assert info['r_source']=='sc-owned-studio/studio.R'
    assert 'typed_parent_selection' in info['native_r_features']
    assert 'pending' in info['availability']
