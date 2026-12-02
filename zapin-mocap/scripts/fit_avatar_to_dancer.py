"""
fit_avatar_to_dancer.py
Reshapes the avatar (skeleton AND mesh) to one dancer's body, before attach_trackers_to_avatar.py.

WHAT IT DOES
1. Scales the whole avatar to the dancer's height, stands it on the floor at the world centre, and applies
   the transforms (the attach script needs scale 1 and the avatar at the origin).
2. Sets the thighs, shins, upper arms and forearms to the dancer's lengths (stretched along the bone only, so
   limbs get longer, not fatter), the torso so the hip joint to base of neck matches, and the hands
   (with fingers, scaled evenly) to the wrist-to-fingertip length.
3. Stands it on the floor again and prints the lengths it reached; stops with an error if any is off by
   more than 5 mm.

The measurements are personal data, so they are NOT in this file: they are read from DANCER_FILE
(git-ignored, in zapin-mocap/private/). Head, neck, feet, shoulder and hip spacing are left as they are.

HOW TO USE
Run it on a COPY of the avatar file (it applies the Mirror and Armature modifiers to the mesh and
rewrites the rest pose; this can't be undone after saving):
  blender -b BASEmodel_copy.blend --python fit_avatar_to_dancer.py
or open the copy in Blender, Scripting tab > Text > Open > Run Script. Then save.
"""

import json
import bpy
from mathutils import Matrix, Vector

# ============================== SETTINGS ==============================
DANCER_FILE = "//../zapin-mocap/private/D03_bones.json"   # "//" = folder of the .blend file, Blender Files/ (D01: D01_bones.json, D02: D02_bones_estimated.json)
ARMATURE_NAME = "Armature"
LIMBS = {                          # measurement -> bones stretched along their length (BASEmodel's names)
    "thigh": ["upperleg.L", "upperleg.R"],
    "shin": ["lowerleg.L", "lowerleg.R"],
    "upper_arm": ["upperarm.L", "upperarm.R"],
    "forearm": ["lowerarm.L", "lowerarm.R"],
}
TORSO = ["wiest", "hip", "chest"]  # stretched together so hip joint -> base of neck matches
HIP_JOINT = "upperleg.L"           # its head = the hip joint
NECK = "neck"                      # its head = the base of the neck
HANDS = {"hand.L": "lowerfinger3.L", "hand.R": "lowerfinger3.R"}   # hand bone -> middle fingertip bone
# =====================================================================


def skinned_meshes(arm):
    return [o for o in bpy.data.objects if o.type == "MESH"
            and any(m.type == "ARMATURE" and m.object == arm for m in o.modifiers)]


def mesh_z_range(meshes):
    dg = bpy.context.evaluated_depsgraph_get()
    zs = []
    for o in meshes:
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        zs += [(e.matrix_world @ v.co).z for v in me.vertices]
        e.to_mesh_clear()
    return min(zs), max(zs)


def apply_transforms(arm, meshes):
    """Bake location/rotation/scale into the data so the avatar sits at the origin with scale 1."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in [arm] + meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def stand_on_floor(arm, meshes):
    z0, _ = mesh_z_range(meshes)
    arm.location.z -= z0
    bpy.context.view_layer.update()
    apply_transforms(arm, meshes)


def tip_distance(arm, hand, tip):
    b = arm.data.bones
    return (b[tip].tail_local - b[hand].head_local).length


def main():
    with open(bpy.path.abspath(DANCER_FILE)) as f:
        d = json.load(f)
    arm = bpy.data.objects[ARMATURE_NAME]
    meshes = skinned_meshes(arm)
    if not meshes:
        raise RuntimeError(f"No mesh is skinned to '{ARMATURE_NAME}'.")
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")

    # --- 1. whole avatar to the dancer's height ---
    z0, z1 = mesh_z_range(meshes)
    k = d["height"] / (z1 - z0)
    arm.matrix_world = Matrix.Scale(k, 4) @ arm.matrix_world
    bpy.context.view_layer.update()
    stand_on_floor(arm, meshes)
    print(f"Scaled the whole avatar by {k:.4f} to {d['height']:.2f} m")

    # --- 2. per-bone stretch, done as a pose, then applied to the mesh and made the new rest pose ---
    bones = arm.data.bones
    scale = {b.name: Vector((1, 1, 1)) for b in bones}
    for key, names in LIMBS.items():
        for n in names:
            scale[n].y = d[key] / bones[n].length
    torso_now = bones[NECK].head_local.z - bones[HIP_JOINT].head_local.z
    for n in TORSO:
        scale[n].y = (d["neck_height"] - d["hip_height"]) / torso_now
    for hand, tip in HANDS.items():
        s = d["hand"] / tip_distance(arm, hand, tip)
        for b in [bones[hand]] + list(bones[hand].children_recursive):
            scale[b.name] = Vector((s, s, s))

    rest = {b.name: b.matrix_local.copy() for b in bones}
    new = {}

    def place(b):
        if b.parent:
            p = b.parent.name
            head = new[p] @ rest[p].inverted() @ rest[b.name].translation
        else:
            # unparented helper bones (e.g. IK targets at the ankle) move with the nearest placed bone
            near = min((n for n in new), key=lambda n: (rest[n].translation - rest[b.name].translation).length,
                       default=None)
            head = rest[b.name].translation + (new[near].translation - rest[near].translation if near else Vector())
        new[b.name] = Matrix.Translation(head) @ rest[b.name].to_3x3().to_4x4() @ Matrix.Diagonal(scale[b.name].to_4d())
        for c in b.children:
            place(c)

    roots = sorted((b for b in bones if b.parent is None), key=lambda b: b.name not in TORSO)
    for r in roots:
        place(r)

    # constraints off and parent scale not inherited, so each pose matrix lands exactly as set
    muted = {(pb.name, c.name): c.mute for pb in arm.pose.bones for c in pb.constraints}
    for pb in arm.pose.bones:
        for c in pb.constraints:
            c.mute = True
    inherit = {b.name: b.inherit_scale for b in bones}
    for b in bones:
        b.inherit_scale = "NONE"

    def set_pose(b):
        arm.pose.bones[b.name].matrix = new[b.name]
        bpy.context.view_layer.update()
        for c in b.children:
            set_pose(c)
    for r in roots:
        set_pose(r)
    worst = max((arm.pose.bones[n].matrix.translation - m.translation).length for n, m in new.items())
    assert worst < 1e-4, f"pose didn't land on the planned joints (off by {worst * 1000:.2f} mm)"

    for o in meshes:
        with bpy.context.temp_override(object=o, active_object=o):
            for m in list(o.modifiers):
                if m.type == "ARMATURE" and m.object is None:
                    o.modifiers.remove(m)                    # empty Armature modifiers do nothing
            while o.modifiers[0].type != "ARMATURE":
                bpy.ops.object.modifier_apply(modifier=o.modifiers[0].name)   # e.g. Mirror, before the skin
            m = o.modifiers[0]
            keep = {a: getattr(m, a) for a in ("name", "use_vertex_groups", "use_bone_envelopes",
                                               "use_deform_preserve_volume", "use_multi_modifier",
                                               "vertex_group", "invert_vertex_group")}
            bpy.ops.object.modifier_apply(modifier=m.name)          # bake the stretched pose into the mesh
            m = o.modifiers.new(keep["name"], "ARMATURE")
            m.object = arm
            for a, v in keep.items():
                setattr(m, a, v)
            o.modifiers.move(len(o.modifiers) - 1, 0)

    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.armature_apply(selected=False)            # the stretched pose becomes the rest pose
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in bones:
        b.inherit_scale = inherit[b.name]
    for pb in arm.pose.bones:
        for c in pb.constraints:
            c.mute = muted[(pb.name, c.name)]
    stand_on_floor(arm, meshes)

    # --- 3. check ---
    got = {key: bones[names[0]].length for key, names in LIMBS.items()}
    got["hand"] = tip_distance(arm, *next(iter(HANDS.items())))
    got["hip_height"] = bones[HIP_JOINT].head_local.z
    got["neck_height"] = bones[NECK].head_local.z
    z0, z1 = mesh_z_range(meshes)
    got["height"] = z1 - z0
    print("\n=== Avatar fitted to dancer ===")
    print(f"{'':<12} {'target':>8} {'avatar':>8}")
    for key in ("height", "hip_height", "neck_height", "thigh", "shin", "upper_arm", "forearm", "hand"):
        print(f"{key:<12} {d[key]:8.3f} {got[key]:8.3f}")
    limbs_off = [k for k in list(LIMBS) + ["hand"] if abs(got[k] - d[k]) > 0.005]
    assert not limbs_off, f"these lengths missed by more than 5 mm: {limbs_off}"
    print("(Height, hip and neck height follow from the limbs; head and feet are unchanged.)")


main()
