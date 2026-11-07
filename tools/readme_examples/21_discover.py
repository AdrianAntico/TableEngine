import tableengine as te

print(te.theme_names())
print(sorted(te.table_defaults()))
print(te.layout_options()["mode"])
print(sorted(te.style_options()))
print(te.grid_assets()["version"], te.grid_assets()["enterprise"])
