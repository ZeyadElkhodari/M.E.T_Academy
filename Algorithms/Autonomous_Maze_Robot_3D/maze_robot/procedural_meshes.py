"""Procedural Panda3D geometry and texture builders with zero external asset dependencies."""
import math
import random
from panda3d.core import (
    Geom,
    GeomNode,
    GeomTriangles,
    GeomVertexData,
    GeomVertexFormat,
    GeomVertexWriter,
    PNMImage,
    SamplerState,
    Texture,
)


def _finalize_geom(parent, name, vdata, tris, color, texture=None, two_sided=False):
    geom = Geom(vdata)
    geom.addPrimitive(tris)
    node = GeomNode(name)
    node.addGeom(geom)
    np = parent.attachNewNode(node)
    np.setColor(*color)
    if texture is not None:
        np.setTexture(texture)
    if two_sided:
        np.setTwoSided(True)
    return np


def make_box(parent, name, half_extents, color=(1, 1, 1, 1), texture=None, uv_scale=(1.0, 1.0, 1.0)):
    """Create a centered box with outward normals and per-face UVs."""
    hx, hy, hz = half_extents
    sx, sy, sz = uv_scale
    vdata = GeomVertexData(name, GeomVertexFormat.getV3n3t2(), Geom.UHStatic)
    vertex = GeomVertexWriter(vdata, 'vertex')
    normal = GeomVertexWriter(vdata, 'normal')
    uv = GeomVertexWriter(vdata, 'texcoord')
    tris = GeomTriangles(Geom.UHStatic)

    faces = [
        # +Z top
        ((0, 0, 1), [(-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)],
         [(0, 0), (sx, 0), (sx, sy), (0, sy)]),
        # -Z bottom
        ((0, 0, -1), [(-hx, hy, -hz), (hx, hy, -hz), (hx, -hy, -hz), (-hx, -hy, -hz)],
         [(0, 0), (sx, 0), (sx, sy), (0, sy)]),
        # +Y front
        ((0, 1, 0), [(hx, hy, -hz), (-hx, hy, -hz), (-hx, hy, hz), (hx, hy, hz)],
         [(0, 0), (sx, 0), (sx, sz), (0, sz)]),
        # -Y back
        ((0, -1, 0), [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz)],
         [(0, 0), (sx, 0), (sx, sz), (0, sz)]),
        # +X right
        ((1, 0, 0), [(hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz), (hx, -hy, hz)],
         [(0, 0), (sy, 0), (sy, sz), (0, sz)]),
        # -X left
        ((-1, 0, 0), [(-hx, hy, -hz), (-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, hz)],
         [(0, 0), (sy, 0), (sy, sz), (0, sz)]),
    ]

    idx = 0
    for nrm, corners, coords in faces:
        for corner, tcoord in zip(corners, coords):
            vertex.addData3(*corner)
            normal.addData3(*nrm)
            uv.addData2(*tcoord)
        tris.addVertices(idx, idx + 1, idx + 2)
        tris.addVertices(idx, idx + 2, idx + 3)
        idx += 4

    return _finalize_geom(parent, name, vdata, tris, color, texture=texture)


def make_cylinder(parent, name, radius, height, color=(1, 1, 1, 1), segments=28, texture=None):
    """Create a Z-aligned cylinder with outward normals and flat caps."""
    vdata = GeomVertexData(name, GeomVertexFormat.getV3n3t2(), Geom.UHStatic)
    vertex = GeomVertexWriter(vdata, 'vertex')
    normal = GeomVertexWriter(vdata, 'normal')
    uv = GeomVertexWriter(vdata, 'texcoord')
    tris = GeomTriangles(Geom.UHStatic)
    half = height / 2.0

    # Side ring vertices (duplicated seam for crisp UVs)
    for i in range(segments + 1):
        u = i / segments
        a = 2.0 * math.pi * u
        ca, sa = math.cos(a), math.sin(a)
        x, y = radius * ca, radius * sa
        vertex.addData3(x, y, -half)
        normal.addData3(ca, sa, 0)
        uv.addData2(u, 0.0)
        vertex.addData3(x, y, half)
        normal.addData3(ca, sa, 0)
        uv.addData2(u, 1.0)

    for i in range(segments):
        b0 = 2 * i
        t0 = b0 + 1
        b1 = 2 * (i + 1)
        t1 = b1 + 1
        tris.addVertices(b0, b1, t1)
        tris.addVertices(b0, t1, t0)

    # Bottom and top caps with dedicated flat-normal vertices
    bot_center = (segments + 1) * 2
    vertex.addData3(0, 0, -half)
    normal.addData3(0, 0, -1)
    uv.addData2(0.5, 0.5)
    bot_ring_start = bot_center + 1
    for i in range(segments):
        a = 2.0 * math.pi * i / segments
        ca, sa = math.cos(a), math.sin(a)
        vertex.addData3(radius * ca, radius * sa, -half)
        normal.addData3(0, 0, -1)
        uv.addData2(0.5 + 0.5 * ca, 0.5 + 0.5 * sa)

    top_center = bot_ring_start + segments
    vertex.addData3(0, 0, half)
    normal.addData3(0, 0, 1)
    uv.addData2(0.5, 0.5)
    top_ring_start = top_center + 1
    for i in range(segments):
        a = 2.0 * math.pi * i / segments
        ca, sa = math.cos(a), math.sin(a)
        vertex.addData3(radius * ca, radius * sa, half)
        normal.addData3(0, 0, 1)
        uv.addData2(0.5 + 0.5 * ca, 0.5 + 0.5 * sa)

    for i in range(segments):
        j = (i + 1) % segments
        tris.addVertices(bot_center, bot_ring_start + j, bot_ring_start + i)
        tris.addVertices(top_center, top_ring_start + i, top_ring_start + j)

    return _finalize_geom(parent, name, vdata, tris, color, texture=texture)


def make_sphere(parent, name, radius, color=(1, 1, 1, 1), rings=12, segments=20):
    """Create a UV sphere with outward normals."""
    vdata = GeomVertexData(name, GeomVertexFormat.getV3n3t2(), Geom.UHStatic)
    vertex = GeomVertexWriter(vdata, 'vertex')
    normal = GeomVertexWriter(vdata, 'normal')
    uv = GeomVertexWriter(vdata, 'texcoord')
    tris = GeomTriangles(Geom.UHStatic)

    for r in range(rings + 1):
        v = r / rings
        phi = math.pi * v
        sp, cp = math.sin(phi), math.cos(phi)
        for c in range(segments + 1):
            u = c / segments
            theta = 2.0 * math.pi * u
            nx = sp * math.cos(theta)
            ny = sp * math.sin(theta)
            nz = cp
            vertex.addData3(radius * nx, radius * ny, radius * nz)
            normal.addData3(nx, ny, nz)
            uv.addData2(u, v)

    stride = segments + 1
    for r in range(rings):
        for c in range(segments):
            a = r * stride + c
            b = a + 1
            d = (r + 1) * stride + c
            e = d + 1
            tris.addVertices(a, d, b)
            tris.addVertices(b, d, e)

    return _finalize_geom(parent, name, vdata, tris, color)


def make_torus(parent, name, major_radius, minor_radius, color=(1, 1, 1, 1), segments=40, sides=12):
    """Create a torus ring in the XY plane with outward normals."""
    vdata = GeomVertexData(name, GeomVertexFormat.getV3n3t2(), Geom.UHStatic)
    vertex = GeomVertexWriter(vdata, 'vertex')
    normal = GeomVertexWriter(vdata, 'normal')
    uv = GeomVertexWriter(vdata, 'texcoord')
    tris = GeomTriangles(Geom.UHStatic)

    for i in range(segments + 1):
        u_t = i / segments
        u = 2.0 * math.pi * u_t
        cu, su = math.cos(u), math.sin(u)
        for j in range(sides + 1):
            v_t = j / sides
            v = 2.0 * math.pi * v_t
            cv, sv = math.cos(v), math.sin(v)
            nx, ny, nz = cu * cv, su * cv, sv
            ring_r = major_radius + minor_radius * cv
            vertex.addData3(ring_r * cu, ring_r * su, minor_radius * sv)
            normal.addData3(nx, ny, nz)
            uv.addData2(u_t, v_t)

    stride = sides + 1
    for i in range(segments):
        for j in range(sides):
            a = i * stride + j
            b = (i + 1) * stride + j
            c = i * stride + (j + 1)
            d = (i + 1) * stride + (j + 1)
            tris.addVertices(a, b, c)
            tris.addVertices(b, d, c)

    return _finalize_geom(parent, name, vdata, tris, color)


def _to_texture(img, name, wrap=Texture.WMRepeat):
    tex = Texture(name)
    tex.load(img)
    tex.setWrapU(wrap)
    tex.setWrapV(wrap)
    tex.setMinfilter(SamplerState.FTLinearMipmapLinear)
    tex.setMagfilter(SamplerState.FTLinear)
    tex.setAnisotropicDegree(4)
    return tex


def create_concrete_texture():
    """Generate a subtle light-gray architectural cast-concrete texture."""
    size = 128
    img = PNMImage(size, size)
    rng = random.Random(404)
    for y in range(size):
        # Subtle vertical architectural shading & formwork variation
        v_grad = 0.96 + 0.05 * (1.0 - y / (size - 1))
        for x in range(size):
            grain = rng.uniform(-0.036, 0.036)
            micro = 0.012 * math.sin(x * 0.25) * math.cos(y * 0.25)
            seam = -0.055 if (x in (0, 1) or y in (63, 64)) else 0.0
            val = max(0.68, min(1.0, 0.93 * v_grad + grain + micro + seam))
            img.setXel(x, y, val * 0.99, val, val * 1.01)
    return _to_texture(img, 'concrete-wall-tex')


def create_floor_texture():
    """Generate a clean light neutral concrete floor slab texture."""
    size = 128
    img = PNMImage(size, size)
    rng = random.Random(707)
    for y in range(size):
        for x in range(size):
            grain = rng.uniform(-0.016, 0.016)
            is_grout = x < 2 or y < 2
            base = (0.83 + grain * 0.5) if is_grout else (0.96 + grain)
            base = max(0.75, min(1.0, base))
            img.setXel(x, y, base * 0.99, base, base * 1.01)
    return _to_texture(img, 'limestone-floor-tex')


def create_hazard_texture():
    """Generate an industrial hazard-stripe texture for dynamic obstacles."""
    size = 128
    img = PNMImage(size, size)
    for y in range(size):
        for x in range(size):
            stripe = ((x + y) // 16) % 2 == 0
            if y < 14 or y > size - 15:
                img.setXel(x, y, 0.22, 0.20, 0.22)
            elif stripe:
                img.setXel(x, y, 0.86, 0.34, 0.25)
            else:
                img.setXel(x, y, 0.30, 0.22, 0.24)
    return _to_texture(img, 'dynamic-hazard-tex')
