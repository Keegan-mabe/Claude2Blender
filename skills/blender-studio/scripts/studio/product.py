"""Working with the user's product without changing it: copies and colour variants (see materials/colorways.md).

A "product" here is one root object (usually an empty) with the parts parented under it, origin on the floor
under the middle of the product, long axis along local +Y with the front or business end toward +Y.
"""
import bpy

from . import materials


def parts(root):
    return [root] + list(root.children_recursive)


def meshes(root):
    return [o for o in parts(root) if o.type == "MESH" and not o.hide_render]


def duplicate(root, coll, matrix, name=None):
    """Linked-data copy of the visible hierarchy, placed at `matrix`. The original is untouched."""
    keep = [root] + [o for o in root.children_recursive if not o.hide_render]
    mapping = {}
    for o in keep:
        c = o.copy()
        coll.objects.link(c)
        mapping[o] = c
    for o, c in mapping.items():
        if o.parent in mapping:
            c.parent = mapping[o.parent]
            c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        elif o is not root:
            c.parent = None
    top = mapping[root]
    top.parent = None
    top.matrix_world = matrix
    if name:
        top.name = name
    for c in mapping.values():
        c.hide_render = False
    return top


def variant_material(base_name, tag, linear_rgb):
    """Copy of the shell material in another colour, same grain and roughness."""
    name = f"{base_name}__{tag}"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials[base_name].copy()
    m.name = name
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Base Color"].default_value = (*linear_rgb, 1)
        if n.type == "RGB":
            n.outputs[0].default_value = (*linear_rgb, 1)
    return m


def recolor(root, base_name, hex_code=None, tag=None):
    """Swap every slot using the shell material (or an earlier variant of it) to a colour.
    Slots become object-linked, so copies sharing the mesh keep their own colour. hex_code=None restores the original."""
    target = bpy.data.materials[base_name] if hex_code is None else variant_material(base_name, tag or hex_code.lstrip("#"), materials.lin(hex_code))
    count = 0
    for o in meshes(root):
        for slot in o.material_slots:
            m = slot.material
            if m and (m.name == base_name or m.name.startswith(base_name + "__")):
                slot.link = "OBJECT"
                slot.material = target
                count += 1
    print("RECOLOR", root.name, target.name, "slots", count)
    return count
