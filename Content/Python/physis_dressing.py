"""Set dressing for the barren levels (author, 2026-11-22: "Most levels are too barren. Please fill them up with assets
that are fitting for each level.").

The work is split so that placement can be worked out, and looked at from above, without the editor:

  survey:<Level>   editor, read-only: every actor of the level, with its box, and every solid instance
                   -> Saved/Dressing/<Level>/survey.json
  meshes           editor, read-only: bounds, materials and collision of every mesh a recipe may use
                   -> Saved/Dressing/meshes.json
  (Tools/dressing/plan.py <Level>: plain Python. The level's recipe (Tools/dressing/recipes.py), its plan module and
   height grid, and the survey -> Art/Meshes/<Level>/dressing.json, plus a top-down picture in Saved/Dressing/<Level>)
  apply:<Level>    editor, writes: removes the level's dressing folder, places dressing.json in it (one instanced actor
                   per mesh and kind) and saves the level
  audit:<Level>    editor, read-only, the level open: base materials on the dressing that lack the 'used with instanced
                   static meshes' or 'used with Nanite' flag a packaged game needs (flags({path: [flag]}) sets and saves them)
  remove:<Level>   editor, writes: takes the dressing out again

The dressing folder ('HalcyonDressing', 'ArdentDressing', ...) is a sibling of the level's own folders, so a level
rebuild (which clears 'Halcyon' and everything under 'Halcyon/') and a scenario run ('HalcyonScene') both leave it alone,
and a rerun of apply replaces exactly what apply made. The dressing's meshes never collide (most scanned props have no
collision shapes); solid items get hidden boxes instead ('Dress Blockers', the engine cube) with the engine's
InvisibleWallDynamic profile: they stop Physis and the camera, but traces on the Visibility channel (the scans,
line-of-sight checks, the game logic's LineTraceByChannel calls) pass through them.

Run headless with Saved/Dressing/run/ue.sh OP [OP ...] (results in Saved/Dressing/run/<op>.json), or in the open editor
with a script that imports this module and calls execute(op).
"""
import importlib
import json
import pathlib

import unreal

ROOT = pathlib.Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
OUT = ROOT / 'Saved/Dressing'
LEVELS = {'L_Arche': 'arche', 'L_Halcyon': 'halcyon', 'L_Hesper': 'hesper', 'L_Morrow': 'morrow', 'L_Asteria': 'asteria',
          'L_Threshold': 'threshold', 'L_Ardent': 'ardent', 'L_Fallow': 'fallow', 'L_Eschatia': 'eschatia', 'L_Mneme': 'mneme'}
# Where the recipes take their meshes from.
LIBRARY = ('/Game/Grove/Scans', '/Game/Grove/Meshes', '/Game/Arche/Meshes', '/Game/Halcyon/Meshes', '/Game/Hesper/Meshes',
           '/Game/Morrow/Meshes', '/Game/Asteria/Meshes', '/Game/Threshold/Meshes', '/Game/Ardent/Meshes', '/Game/Aithra/Meshes', '/Game/Fallow/Meshes', '/Game/Eschatia/Meshes', '/Game/Mneme/Meshes',
           '/Game/Conclave/Meshes', '/Game/AncientTreasures', '/Game/OldWest', '/Game/SICKA_MouldingSet')
SOLID_PROFILE = 'InvisibleWallDynamic'
TAG = 'PhysisDressing'


def actors():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def world_name():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    return world.get_name() if world else None


def _v(v):
    return [round(v.x, 1), round(v.y, 1), round(v.z, 1)]


def _r(r):
    return [round(r.roll, 2), round(r.pitch, 2), round(r.yaw, 2)]


def _transform(t):
    return _v(t.translation) + _r(t.rotation.rotator()) + _v(t.scale3d)


def _bounds(mesh, cache):
    path = mesh.get_path_name().split('.')[0]
    if path not in cache:
        box = mesh.get_bounding_box()
        cache[path] = [_v(box.min), _v(box.max)]
    return path


def survey(level):
    """Every actor of the level: label, class, folder, transform, world box; for static mesh components their mesh and
    collision profile; for instanced components the instances of solid or large meshes (grass and other non-colliding
    small cover is only counted)."""
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if world_name() != level:
        les.load_level('/Game/Levels/' + level)
    if world_name() != level:
        raise RuntimeError('could not open ' + level)
    meshes, rows = {}, []
    for actor in actors().get_all_level_actors():
        if isinstance(actor, unreal.WorldSettings):
            continue
        row = {'label': actor.get_actor_label(), 'class': actor.get_class().get_name(), 'folder': str(actor.get_folder_path()),
               'loc': _v(actor.get_actor_location()), 'rot': _r(actor.get_actor_rotation()), 'scale': _v(actor.get_actor_scale3d())}
        try:
            row['tags'] = [str(t) for t in actor.get_editor_property('tags')]
        except Exception:
            pass
        for key in ('Key', 'Radius', 'Need', 'Until'):
            try:
                value = actor.get_editor_property(key)
                row.setdefault('props', {})[key] = value if isinstance(value, (int, float, bool)) else str(value)
            except Exception:
                pass
        try:
            origin, extent = actor.get_actor_bounds(False)
            row['aabb'] = _v(origin) + _v(extent)
        except Exception:
            pass
        parts = []
        for part in actor.get_components_by_class(unreal.StaticMeshComponent):
            mesh = part.get_editor_property('static_mesh')
            if mesh is None:
                continue
            path = _bounds(mesh, meshes)
            profile = str(part.get_collision_profile_name())
            entry = {'mesh': path, 'profile': profile}
            if isinstance(part, unreal.InstancedStaticMeshComponent):
                count = part.get_instance_count()
                lo, hi = meshes[path]
                size = max(hi[i] - lo[i] for i in range(3))
                entry['n'] = count
                if profile != 'NoCollision' or size > 250.0:
                    out = []
                    for index in range(count):
                        t = part.get_instance_transform(index, True)
                        if isinstance(t, tuple):
                            t = t[-1]
                        if t is not None:
                            out.append(_transform(t))
                    entry['rows'] = out
            else:
                entry['world'] = _transform(part.get_world_transform())
            parts.append(entry)
        if parts:
            row['parts'] = parts
        rows.append(row)
    target = OUT / level
    target.mkdir(parents=True, exist_ok=True)
    (target / 'survey.json').write_text(json.dumps({'level': level, 'actors': rows, 'meshes': meshes}))
    classes = {}
    for row in rows:
        classes[row['class']] = classes.get(row['class'], 0) + 1
    return {'actors': len(rows), 'meshes': len(meshes), 'classes': classes}


def meshes():
    """Bounds (cm, the mesh's own axes), materials (path, blend mode, two-sided), Nanite and simple collision count of
    every static mesh under LIBRARY."""
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    out, failed = {}, []
    for root in LIBRARY:
        for data in registry.get_assets_by_path(root, True):
            if str(data.asset_class_path.asset_name) != 'StaticMesh':
                continue
            path = str(data.package_name)
            try:
                mesh = data.get_asset()
                box = mesh.get_bounding_box()
                mats = []
                for slot in mesh.static_materials:
                    mi = slot.material_interface
                    if mi is None:
                        mats.append(None)
                        continue
                    base = mi.get_base_material()
                    mats.append([mi.get_path_name().split('.')[0], str(base.get_editor_property('blend_mode')).split('.')[-1].split(':')[0],
                                 bool(base.get_editor_property('two_sided'))])
                row = {'min': _v(box.min), 'max': _v(box.max), 'mats': mats}
                try:
                    row['nanite'] = bool(mesh.get_editor_property('nanite_settings').get_editor_property('enabled'))
                except Exception:
                    pass
                if editor is not None:
                    try:
                        row['simple'] = editor.get_simple_collision_count(mesh)
                        row['complexity'] = str(editor.get_collision_complexity(mesh)).split('.')[-1]
                    except Exception as error:
                        failed.append('%s collision: %s' % (path, error))
                out[path] = row
            except Exception as error:
                failed.append('%s: %s' % (path, error))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'meshes.json').write_text(json.dumps(out, indent=0))
    return {'meshes': len(out), 'failed': failed[:40]}


def instanced(label, asset, rows, solid, cull, shadow, folder, rt, wpo_off=7000):
    """One actor holding every instance of one mesh in a hierarchical instanced component (as physis_grove_level's
    instanced(), with the dressing's own collision)."""
    import physis_conclave_tools as cn
    failed = []
    actor = actors().spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0))
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    actor.static_mesh_component.set_collision_profile_name('NoCollision')
    subobjects = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    root = subobjects.k2_gather_subobject_data_for_instance(actor)[0]
    handle, _ = subobjects.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.HierarchicalInstancedStaticMeshComponent,
                                                                          blueprint_context=None))
    part = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle))
    part.set_static_mesh(asset)
    part.set_collision_profile_name(SOLID_PROFILE if solid else 'NoCollision')
    part.set_editor_property('cast_shadow', shadow)
    part.set_editor_property('instance_end_cull_distance', int(cull))
    part.set_editor_property('instance_start_cull_distance', int(cull * .8))
    if shadow:
        cn.try_set(part, 'shadow_cache_invalidation_behavior', unreal.ShadowCacheInvalidationBehavior.RIGID, failed)
    cn.try_set(part, 'world_position_offset_disable_distance', int(wpo_off), failed)
    if not rt:
        cn.rt_skip(part, failed)
    transforms = [unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll, pitch, yaw), unreal.Vector(sx, sy, sz))
                  for x, y, z, pitch, yaw, roll, sx, sy, sz in rows]
    part.add_instances(transforms, False, True)
    actor.set_editor_property('tags', [TAG])
    return actor, part, failed


def apply(level):
    """Places Art/Meshes/<Level>/dressing.json in the level's dressing folder (removing what an earlier apply put
    there) and saves the level."""
    key = LEVELS[level]
    tools = importlib.import_module('physis_%s_tools' % key)
    build = importlib.import_module('physis_%s_level' % key)
    data = json.loads((tools.ART / 'dressing.json').read_text())
    if data.get('level') != level:
        raise RuntimeError('dressing.json is for %s, not %s' % (data.get('level'), level))
    folder = tools.FOLDER + 'Dressing'
    removed = build.open_level((folder,))
    for actor in actors().get_all_level_actors():   # anything tagged by an earlier apply that was moved out of the folder
        try:
            if TAG in [str(t) for t in actor.get_editor_property('tags')]:
                actors().destroy_actor(actor)
                removed += 1
        except Exception:
            pass
    counts, missing, failed, regraded = {}, [], [], 0
    for group in data['groups']:
        asset = unreal.load_asset(group['mesh'])
        if asset is None:
            missing.append(group['mesh'])
            continue
        actor, part, bad = instanced(group['label'], asset, group['rows'], group['solid'], group['cull'], group['shadow'],
                                     folder + '/' + group['set'], group.get('rt', True))
        failed += bad
        if group.get('hidden'):
            # the blockers: boxes that only collide (the scanned props have no collision shapes of their own)
            part.set_visibility(False)
            part.set_editor_property('hidden_in_game', True)
            part.set_editor_property('cast_shadow', False)
            actor.set_actor_hidden_in_game(True)
        if group.get('material'):
            material = unreal.load_asset(group['material'])
            if material is None:
                missing.append(group['material'])
            else:
                for slot in range(max(1, part.get_num_materials())):
                    part.set_material(slot, material)
        elif not group.get('hidden') and hasattr(tools, 'regrade'):
            # the level's own grade for borrowed meshes, as its scatter has (Morrow's frost, Hesper's honey, Asteria's moonlight)
            try:
                regraded += tools.regrade(actor) or 0
            except Exception as error:
                failed.append('regrade %s: %s' % (group['label'], error))
        counts[group['label']] = len(group['rows'])
    build.save_level()
    return {'removed': removed, 'groups': len(counts), 'instances': sum(counts.values()), 'missing': missing,
            'regraded_slots': regraded, 'failed': sorted(set(failed))[:20]}


def audit(level=None, everything=False):
    """The base materials on the open level's dressing that lack a usage flag a packaged game needs: 'used with
    instanced static meshes' for all of them, 'used with Nanite' on Nanite meshes. Read-only; the level must be open
    (it is not loaded here, so the shared editor's map is never switched by an audit)."""
    if level and world_name() != level:
        raise RuntimeError('%s is open, not %s' % (world_name(), level))
    need = {}
    groups = 0
    for actor in actors().get_all_level_actors():
        if not everything:      # everything: every instanced component in the level, not the dressing's alone
            try:
                if TAG not in [str(t) for t in actor.get_editor_property('tags')]:
                    continue
            except Exception:
                continue
        for part in actor.get_components_by_class(unreal.InstancedStaticMeshComponent):
            mesh = part.get_editor_property('static_mesh')
            if mesh is None or part.get_editor_property('hidden_in_game'):
                continue
            groups += 1
            try:
                nanite = bool(mesh.get_editor_property('nanite_settings').get_editor_property('enabled'))
            except Exception:
                nanite = False
            for slot in range(part.get_num_materials()):
                material = part.get_material(slot)
                if material is None:
                    continue
                base = material.get_base_material()
                path = base.get_path_name().split('.')[0]
                row = need.setdefault(path, {'instanced': bool(base.get_editor_property('used_with_instanced_static_meshes')),
                                             'nanite': bool(base.get_editor_property('used_with_nanite')), 'on_nanite': False, 'users': []})
                row['on_nanite'] = row['on_nanite'] or nanite
                if len(row['users']) < 4:
                    row['users'].append(mesh.get_name())
    missing = {k: v for k, v in need.items() if not v['instanced'] or (v['on_nanite'] and not v['nanite'])}
    return {'level': world_name(), 'groups': groups, 'bases': len(need), 'missing': missing}


def flags(wanted):
    """Sets usage flags on base materials and saves them (the editor recompiles their shaders): wanted maps a material
    path to the flags it lacks, 'used_with_instanced_static_meshes' and/or 'used_with_nanite', as audit() reports."""
    done, failed = [], []
    for path, keys in wanted.items():
        base = unreal.load_asset(path)
        if base is None:
            failed.append(path)
            continue
        changed = False
        for key in keys:
            if not base.get_editor_property(key):
                base.set_editor_property(key, True)
                changed = True
        if changed:
            unreal.EditorAssetLibrary.save_loaded_asset(base, False)
            done.append(path)
    return {'saved': done, 'failed': failed}


def remove(level):
    """Takes every dressing actor out of the level again and saves it."""
    key = LEVELS[level]
    tools = importlib.import_module('physis_%s_tools' % key)
    build = importlib.import_module('physis_%s_level' % key)
    removed = build.open_level((tools.FOLDER + 'Dressing',))
    build.save_level()
    return {'removed': removed}


def execute(operation):
    op, _, arg = operation.partition(':')
    if op == 'survey':
        return json.dumps(survey(arg))
    if op == 'meshes':
        return json.dumps(meshes())
    if op == 'apply':
        return json.dumps(apply(arg))
    if op == 'remove':
        return json.dumps(remove(arg))
    if op == 'audit':
        return json.dumps(audit(arg or None))
    if op in ('audit_load', 'audit_all'):      # headless only: opens the level first
        if world_name() != arg:
            unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Levels/' + arg)
        return json.dumps(audit(arg, op == 'audit_all'))
    raise ValueError('unknown dressing operation ' + operation)
