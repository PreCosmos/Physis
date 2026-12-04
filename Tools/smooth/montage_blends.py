# Physis's montages: eased blend curves and blend times by kind (2026-11-21). Every montage had the stock linear
# 0.25 s in and out. Run in the editor: python3 Saved/AuditTools/ue.py py Tools/smooth/montage_blends.py
import unreal, json
FOLDER = '/Game/Characters/Physis/Animations/Katana/Montages'
# first matching prefix wins: (blend in, blend out) in seconds
KINDS = [('AM_Physis_Hit_', (0.10, 0.30)), ('AM_Physis_Impact', (0.10, 0.30)), ('AM_Physis_Dead', (0.15, 0.25)),
         ('AM_Physis_Dodge', (0.16, 0.30)), ('AM_Physis_Evade', (0.16, 0.30)), ('AM_Physis_Block', (0.16, 0.28)),
         ('AM_Physis_Pistol_Fire', (0.06, 0.22)), ('AM_Physis_Pistol_DryFire', (0.06, 0.22)),
         ('AM_Physis_Pistol_', (0.20, 0.30)), ('AM_Physis_', (0.18, 0.35))]
rows = {}
for data in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(FOLDER, recursive=False):
    name = str(data.asset_name)
    if str(data.asset_class_path.asset_name) != 'AnimMontage':
        continue
    m = data.get_asset()
    t_in, t_out = next(v for k, v in KINDS if name.startswith(k))
    for prop, t in (('blend_in', t_in), ('blend_out', t_out)):
        b = m.get_editor_property(prop)
        b.set_editor_property('blend_time', t)
        b.set_editor_property('blend_option', unreal.AlphaBlendOption.HERMITE_CUBIC)
        m.set_editor_property(prop, b)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    rows[name] = [m.get_editor_property('blend_in').get_editor_property('blend_time'), m.get_editor_property('blend_out').get_editor_property('blend_time'), str(m.get_editor_property('blend_in').get_editor_property('blend_option'))]
unreal.EditorAssetLibrary.save_asset('/Game/Characters/Physis/Animations/AnimBP/Physis_ABP_Unarmed', False)
open('/mnt/Games/Unreal Projects/Physis/Saved/Smooth/montage_blends.json', 'w').write(json.dumps(rows, indent=1))
