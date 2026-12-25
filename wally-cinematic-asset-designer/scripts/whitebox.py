"""Build the set first. Example in a Blender script.
Run blender -b --factory-startup --python-exit-code 1 -P example.py -- /path/to/skill_dir

    import bpy, sys
    from pathlib import Path
    from runpy import run_path
    skill_dir = Path(sys.argv[-1])
    Blocking = run_path(str(skill_dir / 'scripts/whitebox.py'))['Blocking']
    wb = Blocking(['passenger'], props=['case'])
    person = wb.person('passenger', (0.08, 0.48, 0.7), height=1.72)
    for frame, xyz in [(1, (0, 0, 0)), (48, (2, 0, 0))]:
        person.location = xyz
        person.keyframe_insert(data_path='location', frame=frame)
    bpy.ops.mesh.primitive_cube_add(size=1)
    case = bpy.context.object
    case.dimensions = (0.32, 0.42, 0.60)
    case.parent = person
    case.location = (-0.5, 0, 0.3)
    wb.prop('case', case)
    wb.check()

Guard ordinary new figures and visible props only. Inspect motion, lighting, framing
and occlusion through the render camera separately. Existing set objects are unchanged.
"""
import bmesh
import bpy
from mathutils import Vector


def _require(test, message):
    if not test:
        raise ValueError('Whitebox: ' + message)


def _geometry(obj):
    mesh = obj.data
    return (tuple(tuple(v.co) for v in mesh.vertices),
            tuple(tuple(p.vertices) for p in mesh.polygons))


class Blocking:
    def __init__(self, people, props=()):
        self.scene = bpy.context.scene
        self.original = set(self.scene.objects)
        self.people, self.props = set(people), set(props)
        self.actors, self.items = {}, {}
        self.collection = self.scene.collection

    def person(self, name, rgb, height=1.7, radius=None, collection=None):
        """Return the cylinder. Its origin is at the feet. The head follows it."""
        _require(name in self.people and name not in self.actors, 'unexpected or duplicate person ' + name)
        rgb = tuple(rgb)
        _require(len(rgb) == 3 and 0 <= min(rgb) <= max(rgb) <= 1 and max(rgb) > min(rgb), 'use a distinct RGB color')
        _require(height > 0 and (radius is None or radius > 0), 'invalid dimensions')
        r = radius if radius is not None else height * 0.12
        head_r = height * 0.09
        h = height - 2 * head_r
        mat = bpy.data.materials.new(name)
        mat.diffuse_color = (*rgb, 1)
        mat.roughness = 1

        def make(part):
            bm = bmesh.new()
            if part == 'body':
                bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32,
                                      radius1=r, radius2=r, depth=h)
                bmesh.ops.translate(bm, vec=Vector((0, 0, h/2)), verts=bm.verts[:])
            else:
                bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=head_r)
            mesh = bpy.data.meshes.new(name + '.' + part)
            bm.to_mesh(mesh)
            bm.free()
            mesh.update()
            mesh.materials.append(mat)
            obj = bpy.data.objects.new(mesh.name, mesh)
            (collection if collection is not None else self.collection).objects.link(obj)
            obj.color = mat.diffuse_color
            return obj

        body, head = make('body'), make('head')
        head.parent = body
        head.location.z = h + head_r
        self.actors[name] = (body, head, _geometry(body), _geometry(head))
        return body

    def prop(self, name, *meshes):
        """Register the actual grey meshes. Set their shape, material and motion in the shot."""
        _require(name in self.props and name not in self.items and meshes, 'unexpected, empty or duplicate prop ' + name)
        self.items[name] = meshes

    def check(self):
        """Raise on omissions, changed marker meshes, color mistakes or stray geometry."""
        _require(self.people == self.actors.keys(), 'missing people ' + str(self.people - self.actors.keys()))
        _require(self.props == self.items.keys(), 'missing props ' + str(self.props - self.items.keys()))
        live = set(self.scene.objects)
        used, colors = set(), set()

        def register(obj, name):
            _require(obj in live and obj not in used and obj.type == 'MESH', 'missing or reused mesh for ' + name)
            _require(len(obj.data.polygons), 'empty mesh for ' + name)
            used.add(obj)
            return {tuple(round(v, 4) for v in slot.material.diffuse_color[:3])
                    for slot in obj.material_slots if slot.material}

        for name, (body, head, base, sphere) in self.actors.items():
            a, b = register(body, name), register(head, name)
            _require(head.parent == body and not body.modifiers and not head.modifiers
                     and _geometry(body) == base and _geometry(head) == sphere, 'changed marker ' + name)
            _require(len(a) == 1 and a == b and a.isdisjoint(colors), 'inconsistent or repeated color ' + name)
            colors.update(a)
        for name, meshes in self.items.items():
            for obj in meshes:
                for color in register(obj, name):
                    _require(max(color) - min(color) < 0.035, 'colored prop ' + name)
        extra = [o.name for o in live - self.original - used if o.type not in {'LIGHT','CAMERA','EMPTY'}]
        _require(not extra, 'unregistered geometry ' + str(extra))
        print('Whitebox geometry OK', sorted(self.people), sorted(self.props))
