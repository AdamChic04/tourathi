#!/usr/bin/env python3
"""Exports a Blender scene to TouRathi's AR model format.

    python3 scripts/ar/export_ar_model.py ar_source/jerash-artemis.blend

Every mesh in the collections named today, restored, planned, sanctuary and
guide is exported with modifiers applied, world transforms, split normals and
the "Col" colour attribute (white when missing). Edit the .blend in Blender,
keep objects in those collections, then run this to update the app.

Format (little endian): model.bin holds, for each part, vertices as 9 float32
(px py pz nx ny nz r g b) followed by uint16 indices; each part has fewer
than 65536 vertices. model.json describes the parts and carries the labels,
narration, sources and assumptions. Coordinates are the app's: metres, +y up,
+z toward a visitor in front of the site. Blender (x, y, z) becomes (x, z, -y).
"""

from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

import bpy

LAYERS = ("today", "restored", "planned", "sanctuary", "guide")
LIMIT = 65000


def layer_mesh(name):
    """All triangles of a layer as (positions, normals, colours) per corner."""
    coll = bpy.data.collections.get(name)
    if coll is None:
        return []
    depsgraph = bpy.context.evaluated_depsgraph_get()
    tris = []
    for obj in coll.all_objects:
        if obj.type != "MESH":
            continue
        ev = obj.evaluated_get(depsgraph)
        mesh = ev.to_mesh()
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        mesh.calc_loop_triangles()
        normals = mesh.corner_normals
        col = mesh.color_attributes.get("Col")
        point_domain = col is not None and col.domain == "POINT"
        for t in mesh.loop_triangles:
            corner = []
            for li in t.loops:
                vi = mesh.loops[li].vertex_index
                p = mw @ mesh.vertices[vi].co
                n = (nm @ normals[li].vector).normalized()
                if col is None:
                    c = (1.0, 1.0, 1.0)
                else:
                    c = col.data[vi if point_domain else li].color[:3]
                corner.append(((p.x, p.z, -p.y), (n.x, n.z, -n.y), tuple(c)))
            tris.append(corner)
        ev.to_mesh_clear()
    return tris


def chunks(tris):
    verts, index, idx = [], {}, []
    for tri in tris:
        if len(verts) + 3 > LIMIT:
            yield verts, idx
            verts, index, idx = [], {}, []
        for p, n, c in tri:
            key = (round(p[0], 4), round(p[1], 4), round(p[2], 4),
                   round(n[0], 3), round(n[1], 3), round(n[2], 3),
                   round(c[0], 3), round(c[1], 3), round(c[2], 3))
            i = index.get(key)
            if i is None:
                i = index[key] = len(verts)
                verts.append(key)
            idx.append(i)
    if idx:
        yield verts, idx


def export(out_dir: Path, site) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    blob = bytearray()
    parts = []
    lo, hi = [1e9] * 3, [-1e9] * 3
    tlo, thi = [1e9] * 3, [-1e9] * 3
    for layer in LAYERS:
        for verts, idx in chunks(layer_mesh(layer)):
            vo = len(blob)
            for v in verts:
                blob += struct.pack("<9f", *v)
                for a in range(3):
                    lo[a], hi[a] = min(lo[a], v[a]), max(hi[a], v[a])
                    if layer in ("today", "restored"):
                        tlo[a], thi[a] = min(tlo[a], v[a]), max(thi[a], v[a])
            io = len(blob)
            blob += struct.pack(f"<{len(idx)}H", *idx)
            while len(blob) % 4:
                blob += b"\0"
            parts.append({"layer": layer, "vertexOffset": vo, "vertexCount": len(verts),
                          "indexOffset": io, "indexCount": len(idx)})
    (out_dir / "model.bin").write_bytes(bytes(blob))
    meta = {
        "id": "jerash-artemis",
        "formatVersion": 1,
        "units": "metres",
        "vertexStride": 36,
        "vertexLayout": ["px", "py", "pz", "nx", "ny", "nz", "r", "g", "b"],
        "indexType": "uint16",
        "source": "ar_source/jerash-artemis.blend (Blender), exported by scripts/ar/export_ar_model.py",
        **site.META,
        "bounds": {"min": [round(v, 3) for v in lo], "max": [round(v, 3) for v in hi]},
        "templeBounds": {"min": [round(tlo[0], 3), 0.0, round(tlo[2], 3)],
                         "max": [round(v, 3) for v in thi]},
        "tabletopScale": 0.01,
        "layers": [
            {"id": "today", "name": {"en": "Standing today", "ar": "القائم اليوم"}},
            {"id": "restored", "name": {"en": "Built, now lost", "ar": "بُني ثم فُقد"}},
            {"id": "planned", "name": {"en": "Planned, never built", "ar": "مخطط ولم يُبنَ"}},
            {"id": "sanctuary", "name": {"en": "Sacred courtyard (approximate)", "ar": "الساحة المقدسة (تقريبية)"}},
            {"id": "guide", "name": {"en": "Guide", "ar": "المرشد"}},
        ],
        "parts": parts,
        "labels": [{"id": i, "position": [round(c, 3) for c in p], "layer": layer,
                    "title": {"en": te, "ar": ta}, "detail": {"en": de, "ar": da}}
                   for (i, p, te, ta, de, da, layer) in site.LABELS],
        "guide": {"position": list(site.GUIDE_POS), "height": 1.9, "script": site.GUIDE_SCRIPT},
        "sources": site.SOURCES,
        "assumptions": site.ASSUMPTIONS,
    }
    (out_dir / "model.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    n_v = sum(p["vertexCount"] for p in parts)
    n_t = sum(p["indexCount"] for p in parts) // 3
    print(f"exported {len(blob) / 1e6:.2f} MB, {n_v} vertices, {n_t} triangles, {len(parts)} parts", flush=True)


if __name__ == "__main__":
    here = Path(__file__).resolve()
    sys.path.insert(0, str(here.parent))
    import artemis_site  # noqa: E402

    bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve()))
    export(here.parents[2] / "assets" / "ar" / "jerash-artemis", artemis_site)
