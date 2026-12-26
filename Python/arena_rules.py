"""Procedural layouts for the arenas of MapCatalog.md. Plain Python, no Unreal:

    python dev-tools/Python/arena_rules.py                 check every layout and draw it to Saved/ArenaPlans
    python dev-tools/Python/arena_rules.py --ini           print the catalog lines for Config/DefaultGame.ini

build_arena_maps.py turns a layout into a level. Lengths are in cm, the two sides start south and north.

Design philosophy (grounded in Arch's "The Secret to Balanced Maps"):
  - Realism and flow beat sterile 180-degree symmetry. Roads, waterways, ridges, building clusters, foliage groves,
    and geological rock features create believable 3-lane spaces with distinct flanks (risk vs. reward).
  - Sightline breaking: building clusters and rock outcrops interrupt spawn-to-spawn sniper lanes while preserving
    clear visual landmarks and leading lines toward the central fight.
  - Hard gameplay rules verified by Arena.problems():
      starts 190 to 240 m apart; four or more roofs of 12 x 12 m within 200 m of the middle; open ground around the
      middle for five locations; enough to destroy; diggable ground; nothing overlapping, outside walls, or on a start.
"""

import math
import os
import random
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import city_life  # noqa: E402

BAY = 600                 # one bay of a generated building
STOREY = 380              # roughly, for the drawings only
SPAWN_CLEAR = 1900
MIDDLE_CLEAR = 1400       # the first location and the first fight
MIN_DESTRUCTIBLE = 20
DLC = ("FrozenHarbour", "NeonRooftops", "CliffsideTemple")


def both(item):
    """The item and the same one half a turn around the middle (for symmetrical structural anchors)."""
    other = dict(item, x=-item["x"], y=-item["y"])
    if "yaw" in other:
        other["yaw"] = (other["yaw"] + 180) % 360
    return [item, other]


def dist_to_segment(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    seg_len_sq = dx * dx + dy * dy
    if seg_len_sq < 1e-6:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / seg_len_sq))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def sample_polyline(points, step):
    """Interpolate evenly spaced (x, y, tangent_deg) samples along a polyline."""
    out = []
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i + 1]
        seg_len = math.hypot(x2 - x1, y2 - y1)
        if seg_len < 1.0:
            continue
        yaw = math.degrees(math.atan2(y2 - y1, x2 - x1))
        n = max(1, int(seg_len / step))
        for k in range(n):
            t = k / n
            out.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, yaw))
    if points:
        last_yaw = out[-1][2] if out else 0.0
        out.append((points[-1][0], points[-1][1], last_yaw))
    return out


def boxes_meet(a, b):
    """Whether two boxes (x, y, half_x, half_y, yaw) on the ground overlap."""
    axes = []
    for box in (a, b):
        c, s = math.cos(math.radians(box[4])), math.sin(math.radians(box[4]))
        axes += [(c, s), (-s, c)]
    for ax, ay in axes:
        spread = 0.0
        for x, y, hx, hy, yaw in (a, b):
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            spread += hx * abs(ax * c + ay * s) + hy * abs(ay * c - ax * s)
        if abs((a[0] - b[0]) * ax + (a[1] - b[1]) * ay) >= spread:
            return False
    return True


class Arena:
    """Collects a believable, play-tested arena layout."""

    def __init__(self, map_id, name, archetype, blurb, theme, half, spawn_y, ground, sky, fluid=None, spawn_z=0, level_path=None):
        self.id, self.half = map_id, half
        self._level_path = level_path
        self.rng = random.Random(zlib.crc32(map_id.encode()))
        self.entry = {"name": name, "archetype": archetype, "blurb": blurb, "theme": theme}
        self.ground, self.sky, self.fluid = ground, sky, fluid
        self.land = []        # flat platforms/terraces/decks
        self.mounds = []      # sculpted rounded hills/berms/ridges
        self.waterways = []   # carved rivers, creeks, canals, lava fissures
        self.caves = []       # 3D voxel tunnels/caverns carved through ridges & cliffs
        self.overhangs = []   # 3D voxel cantilevered rock shelves & arches above floor
        self.roads = []       # spline-like segmented road decks & bridges
        self.bridges = []     # destructible procedural multi-span bridges (piers + girder decks)
        self.buildings = []   # destructible buildings arranged in clusters
        self.props = []       # destructible kit props arranged contextually
        self.scatter = []     # batched foliage & rock instances
        self.spawns = [
            {"x": 0, "y": -spawn_y, "z": spawn_z, "yaw": 90},
            {"x": 0, "y": spawn_y, "z": spawn_z, "yaw": -90},
        ]
        self.styles = {}
        self.lights = []

    # -- terrain & waterways -----------------------------------------------------------------------------------------

    def terrace(self, x, y, width, depth, top, surface=0, mirror=True):
        """Raised land with a flat top (decks, quays, plazas, canyon walls)."""
        item = {"x": x, "y": y, "w": width, "d": depth, "top": top, "surface": surface}
        self.land += both(item) if mirror and (x, y) != (0, 0) else [item]

    def mound(self, x, y, radius, height, surface=1, hole=False, mirror=True):
        """A rounded hill or berm, or with hole=True a hollow carved into the ground."""
        item = {"x": x, "y": y, "r": radius, "height": height, "surface": surface, "hole": hole}
        self.mounds += both(item) if mirror else [item]

    def cave(self, points, radius=620, surface=1, name=""):
        """A 3D voxel cave or flank tunnel carved along (x, y, z) waypoints through a ridge or cliff."""
        pts = [(round(p[0]), round(p[1]), round(p[2])) for p in points]
        self.caves.append({"name": name or ("Cave_%02d" % (len(self.caves) + 1)), "points": pts, "radius": round(radius), "surface": surface})

    def overhang(self, x, y, z, radius=1600, thickness=420, surface=1, mirror=False, name=""):
        """A 3D voxel rock overhang/ledge suspended above the ground so titans can pass underneath."""
        item = {"name": name or ("Overhang_%02d" % (len(self.overhangs) + 1)), "x": round(x), "y": round(y), "z": round(z), "r": round(radius), "thickness": round(thickness), "surface": surface}
        self.overhangs += both(item) if mirror else [item]

    def ridge(self, points, width, height, surface=1, spacing=None):
        """An organic natural terrain ridge/berm built from overlapping flattened mounds."""
        step = spacing or max(900, width * 0.55)
        for px, py, _ in sample_polyline(points, step):
            r = width * self.rng.uniform(0.55, 0.78)
            h = height * self.rng.uniform(0.82, 1.15)
            jx = px + self.rng.uniform(-width * 0.12, width * 0.12)
            jy = py + self.rng.uniform(-width * 0.12, width * 0.12)
            self.mounds.append({"x": round(jx), "y": round(jy), "r": round(r), "height": round(h), "surface": surface, "hole": False})

    def waterway(self, points, width=1100, depth=260, bed_surface=2, bank_rocks=None, bank_pebbles=None, bank_trees=None):
        """A winding channel/river/creek carved organically into the terrain with optional rocky banks & riparian trees."""
        self.waterways.append({
            "points": [(round(p[0]), round(p[1])) for p in points],
            "width": round(width),
            "depth": round(depth),
            "surface": bed_surface,
        })
        if bank_rocks or bank_pebbles or bank_trees:
            samples = sample_polyline(points, max(650, width * 0.6))
            for idx, (px, py, yaw) in enumerate(samples):
                nx = -math.sin(math.radians(yaw))
                ny = math.cos(math.radians(yaw))
                for side in (-1, 1):
                    bx = px + nx * side * (width * 0.55 + self.rng.uniform(80, 320))
                    by = py + ny * side * (width * 0.55 + self.rng.uniform(80, 320))
                    if abs(bx) > self.half - 400 or abs(by) > self.half - 400:
                        continue
                    if self.near_spawn(bx, by, SPAWN_CLEAR * 0.7) or self.on_road(bx, by, 180):
                        continue
                    if bank_rocks and self.rng.random() < 0.72:
                        self._add_scatter(
                            self.rng.choice(bank_rocks),
                            bx, by, self.height_at(bx, by) - 25,
                            self.rng.uniform(0, 360),
                            self.rng.uniform(0.7, 1.45),
                            tilt=self.rng.uniform(-10, 10),
                            collide=True,
                        )
                    if bank_pebbles and self.rng.random() < 0.85:
                        for _ in range(2):
                            ox = bx + self.rng.uniform(-350, 350)
                            oy = by + self.rng.uniform(-350, 350)
                            self._add_scatter(
                                self.rng.choice(bank_pebbles),
                                ox, oy, self.height_at(ox, oy) - 5,
                                self.rng.uniform(0, 360),
                                self.rng.uniform(0.8, 1.6),
                                collide=False,
                            )
                    if bank_trees and idx % 2 == 0 and self.rng.random() < 0.48:
                        tx = px + nx * side * (width * 0.85 + self.rng.uniform(250, 700))
                        ty = py + ny * side * (width * 0.85 + self.rng.uniform(250, 700))
                        if not self.blocked_for_scatter(tx, ty, 300):
                            self._add_scatter(
                                self.rng.choice(bank_trees),
                                tx, ty, self.height_at(tx, ty) - 18,
                                self.rng.uniform(0, 360),
                                self.rng.uniform(0.78, 1.2),
                                collide=False,
                            )

    def bridge(self, x1, y1, x2, y2, width=1050, style="steel_truss", z=None, pier_depth=320, name=""):
        """Add a destructible multi-span procedural bridge (load-bearing piers + girder deck spans)."""
        length = math.hypot(x2 - x1, y2 - y1)
        if length < 600:
            return
        cx, cy = (x1 + x2) * 0.5, (y1 + y2) * 0.5
        yaw = math.degrees(math.atan2(y2 - y1, x2 - x1))
        deck_z = max(self.height_at(x1, y1), self.height_at(x2, y2)) if z is None else z
        span_count = max(1, int(round(length / 1800)))
        span_len = length / span_count
        dx = (x2 - x1) / length
        dy = (y2 - y1) / length
        spans = []
        for i in range(span_count):
            t0 = (i + 0.5) * span_len
            spans.append({
                "x": round(x1 + dx * t0),
                "y": round(y1 + dy * t0),
                "z": round(deck_z),
                "yaw": round(yaw, 1),
                "length": round(span_len),
                "width": round(width),
            })
        piers = []
        for i in range(span_count + 1):
            t0 = i * span_len
            piers.append({
                "x": round(x1 + dx * t0),
                "y": round(y1 + dy * t0),
                "base_z": round(deck_z - pier_depth),
                "top_z": round(deck_z),
                "radius": round(min(320, width * 0.28)),
                "is_abutment": i == 0 or i == span_count,
            })
        self.bridges.append({
            "name": name or ("Bridge_%02d" % (len(self.bridges) + 1)),
            "x": round(cx), "y": round(cy), "z": round(deck_z),
            "x1": round(x1), "y1": round(y1), "x2": round(x2), "y2": round(y2),
            "yaw": round(yaw, 1), "length": round(length), "width": round(width),
            "pier_depth": round(pier_depth), "style": style,
            "spans": spans, "piers": piers,
        })

    def road(self, points, width=900, kind="asphalt", curbs=True, markings=True, bridge_over_water=True, bridge_style=None, name=""):
        """A ground-conforming road polyline. Automatically generates destructible bridges where it crosses a waterway."""
        pts = [(round(p[0]), round(p[1])) for p in points]
        z_samples = [self.height_at(px, py) for px, py in pts]
        default_bstyle = bridge_style or ("stone_arch" if kind == "cobble" else "concrete_girder" if kind == "concrete" else "steel_truss")
        is_bridge = False
        if bridge_over_water and self.waterways:
            for i in range(len(pts) - 1):
                x1, y1 = pts[i]
                x2, y2 = pts[i + 1]
                seg_len = math.hypot(x2 - x1, y2 - y1)
                steps = max(4, int(seg_len / 200))
                in_span = False
                span_start = None
                for k in range(steps + 1):
                    t = k / steps
                    mx = x1 + (x2 - x1) * t
                    my = y1 + (y2 - y1) * t
                    wet = self.in_waterway(mx, my, margin=160)
                    if wet and not in_span:
                        in_span = True
                        span_start = (mx, my)
                    elif (not wet or k == steps) and in_span:
                        in_span = False
                        end_pt = (mx, my)
                        if math.hypot(end_pt[0] - span_start[0], end_pt[1] - span_start[1]) >= 750:
                            is_bridge = True
                            # Extend abutments slightly onto firm ground.
                            ux, uy = (x2 - x1) / seg_len, (y2 - y1) / seg_len
                            self.bridge(
                                span_start[0] - ux * 280, span_start[1] - uy * 280,
                                end_pt[0] + ux * 280, end_pt[1] + uy * 280,
                                width=width + 120, style=default_bstyle,
                                name="%s_Br%d" % (name or "Road", len(self.bridges) + 1),
                            )
        self.roads.append({
            "name": name,
            "points": pts,
            "z": z_samples,
            "width": round(width),
            "kind": kind,
            "curbs": curbs,
            "markings": markings,
            "bridge": is_bridge,
        })

    def height_at(self, x, y):
        return max([t["top"] for t in self.land if abs(x - t["x"]) <= t["w"] / 2 and abs(y - t["y"]) <= t["d"] / 2] or [0])

    def in_waterway(self, x, y, margin=0):
        for w in self.waterways:
            pts = w["points"]
            half_w = w["width"] * 0.5 + margin
            for i in range(len(pts) - 1):
                if dist_to_segment(x, y, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]) <= half_w:
                    return True
        return False

    def on_road(self, x, y, margin=0):
        for r in self.roads:
            pts = r["points"]
            half_w = r["width"] * 0.5 + margin
            for i in range(len(pts) - 1):
                if dist_to_segment(x, y, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]) <= half_w:
                    return True
        return False

    def near_spawn(self, x, y, radius):
        return any(math.dist((x, y), (s["x"], s["y"])) < radius for s in self.spawns)

    # -- buildings & props -------------------------------------------------------------------------------------------

    def style(self, name, parent, tint, window=0.6):
        self.styles[name] = {"parent": parent, "tint": tint, "window": window}

    def fits(self, x, y, radius, gap=300, allow_mirror_twin=True, respect_roads=False):
        """Room for something of this radius: inside the walls, clear of starts, middle, and existing solid actors."""
        if max(abs(x), abs(y)) + radius > self.half - 300:
            return False
        if math.hypot(x, y) < MIDDLE_CLEAR + radius:
            return False
        if any(math.dist((x, y), (s["x"], s["y"])) < SPAWN_CLEAR + radius for s in self.spawns):
            return False
        if respect_roads and self.on_road(x, y, radius * 0.55):
            return False
        if allow_mirror_twin and math.hypot(2 * x, 2 * y) < 2 * radius + gap:
            return False
        return all(math.dist((x, y), (o["x"], o["y"])) >= 0.85 * (radius + o["radius"]) + gap for o in self.buildings + self.props)

    def put_building(self, x, y, bays, deep, storeys, style, yaw=0, footprint=0, ruin=0.0, lost=0.0, check=True, gap=300, mirror=True):
        radius = 0.5 * BAY * math.hypot(bays, deep)
        if check and not self.fits(x, y, radius, gap, allow_mirror_twin=mirror):
            return False
        # Keep the building footprint on a single flat ground tier so it never floats off a cliff edge.
        if check:
            z0 = self.height_at(x, y)
            corners = [self.height_at(x + i * radius * 0.55, y + j * radius * 0.55) for i in (-1, 1) for j in (-1, 1)]
            if any(c != z0 for c in corners):
                return False
        item = {
            "x": round(x), "y": round(y), "z": self.height_at(x, y), "yaw": yaw,
            "bays": bays, "deep": deep, "storeys": storeys, "style": style,
            "footprint": footprint, "ruin": ruin, "lost": lost, "radius": radius,
        }
        self.buildings += both(item) if mirror else [item]
        return True

    def cluster(self, cx, cy, style, specs, yaw=0, mirror=False, gap=180):
        """Place a coherent cluster of buildings relative to (cx, cy), rotated by yaw degrees.

        Each spec is (dx, dy, bays, deep, storeys[, extra_dict]).
        """
        rad = math.radians(yaw)
        c, s = math.cos(rad), math.sin(rad)
        placed = 0
        for spec in specs:
            dx, dy, bays, deep, storeys = spec[:5]
            extra = spec[5] if len(spec) > 5 else {}
            wx = cx + c * dx - s * dy
            wy = cy + s * dx + c * dy
            byaw = (yaw + extra.get("yaw", 0)) % 360
            ok = self.put_building(
                wx, wy, bays, deep, storeys,
                extra.get("style", style),
                yaw=byaw,
                footprint=extra.get("footprint", 0),
                ruin=extra.get("ruin", 0.0),
                lost=extra.get("lost", 0.0),
                check=extra.get("check", True),
                gap=extra.get("gap", gap),
                mirror=mirror,
            )
            if ok:
                placed += 1
        return placed

    def put_prop(self, piece, x, y, radius, yaw=0, z=None, check=True, mirror=True):
        if check and not self.fits(x, y, radius, 160, allow_mirror_twin=mirror):
            return False
        item = {
            "piece": piece, "x": round(x), "y": round(y),
            "z": self.height_at(x, y) if z is None else z,
            "yaw": yaw, "radius": radius,
        }
        self.props += both(item) if mirror else [item]
        return True

    def prop_line(self, piece, start, end, count, radius, yaw=0, mirror=False):
        """Line up props contextually (parked cars along a road, containers in a yard, pipe racks between tanks)."""
        x1, y1 = start
        x2, y2 = end
        for i in range(count):
            t = i / max(1, count - 1) if count > 1 else 0.5
            self.put_prop(piece, x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, radius, yaw=yaw, check=True, mirror=mirror)

    def sprinkle(self, count, area, place, what):
        done = 0
        for _ in range(count * 200):
            if done == count:
                break
            x, y = self.rng.uniform(area[0], area[1]), self.rng.uniform(area[2], area[3])
            done += place(x, y)
        if done < count:
            raise ValueError("%s: only %d of %d %s fit" % (self.id, done, count, what))

    def towers(self, spots, bays, deep, storeys, style, **more):
        for x, y in spots:
            if not self.put_building(x, y, bays, deep, storeys, style, **more):
                raise ValueError("%s: no room for a %dx%d tower at %d, %d" % (self.id, bays, deep, x, y))

    def blocks(self, count, area, style, bays=(2, 3), deep=(2, 3), storeys=(2, 6), **more):
        def place(x, y):
            return self.put_building(
                x, y, self.rng.randint(*bays), self.rng.randint(*deep),
                self.rng.randint(*storeys), style, yaw=self.rng.choice((0, 90)), **more,
            )
        self.sprinkle(count, area, place, style + " buildings")

    def litter(self, count, area, pieces, radius, mirror=True):
        def place(x, y):
            return self.put_prop(self.rng.choice(pieces), x, y, radius, self.rng.choice((0, 90, 180, 270)), mirror=mirror)
        self.sprinkle(count, area, place, "props")

    # -- organic foliage clusters & rock features --------------------------------------------------------------------

    def _add_scatter(self, mesh, x, y, z, yaw, size, tilt=0.0, collide=False, kind="foliage"):
        for group in self.scatter:
            if group["mesh"] == mesh and group.get("collide", False) == collide and group.get("kind", "foliage") == kind:
                group["places"].append((round(x), round(y), round(z), round(yaw, 1), round(size, 2), round(tilt, 1)))
                return
        self.scatter.append({
            "mesh": mesh,
            "collide": collide,
            "kind": kind,
            "places": [(round(x), round(y), round(z), round(yaw, 1), round(size, 2), round(tilt, 1))],
        })

    def blocked_for_scatter(self, x, y, pad=220, allow_water=False):
        if abs(x) > self.half - 260 or abs(y) > self.half - 260:
            return True
        if self.near_spawn(x, y, SPAWN_CLEAR * 0.85):
            return True
        if self.on_road(x, y, pad * 0.9):
            return True
        if not allow_water and self.in_waterway(x, y, margin=120):
            return True
        return any(math.dist((x, y), (o["x"], o["y"])) < o["radius"] + pad for o in self.buildings + self.props)

    def foliage_cluster(self, cx, cy, radius, count, core_meshes, edge_meshes=None, size=(0.75, 1.3), sink=18, ground_rocks=None):
        """An organic grove: mature canopy trees clustered inside, younger/dead/edge species around the perimeter."""
        edge_meshes = edge_meshes or core_meshes
        for _ in range(count * 8):
            if count <= 0:
                break
            ang = self.rng.uniform(0, math.tau)
            dist_norm = math.sqrt(self.rng.random())
            # Bias slightly tighter near center for believable canopy clump.
            r = radius * (dist_norm ** 0.85)
            x = cx + math.cos(ang) * r
            y = cy + math.sin(ang) * r
            if self.blocked_for_scatter(x, y, pad=240):
                continue
            use_core = dist_norm < 0.62
            mesh = self.rng.choice(core_meshes if use_core else edge_meshes)
            scale = self.rng.uniform(*(size if use_core else (size[0] * 0.68, size[1] * 0.86)))
            self._add_scatter(mesh, x, y, self.height_at(x, y) - sink, self.rng.uniform(0, 360), scale, collide=False, kind="foliage")
            count -= 1
        if ground_rocks:
            for _ in range(max(2, int(radius / 550))):
                ang = self.rng.uniform(0, math.tau)
                r = radius * self.rng.uniform(0.15, 0.95)
                x = cx + math.cos(ang) * r
                y = cy + math.sin(ang) * r
                if self.blocked_for_scatter(x, y, pad=180):
                    continue
                self._add_scatter(
                    self.rng.choice(ground_rocks),
                    x, y, self.height_at(x, y) - 10,
                    self.rng.uniform(0, 360),
                    self.rng.uniform(0.55, 1.25),
                    tilt=self.rng.uniform(-8, 8),
                    collide=False,
                    kind="rock",
                )

    def rock_feature(self, cx, cy, radius, outcrops, boulders, pebbles=None, count=12, size=(0.8, 1.75), collide_outcrops=True):
        """A layered geological formation: hero outcrops at center, medium boulders radiating out, pebbles on skirt."""
        placed_outcrops = 0
        for _ in range(18):
            if placed_outcrops >= max(1, min(3, count // 4)):
                break
            x = cx + self.rng.uniform(-radius * 0.3, radius * 0.3)
            y = cy + self.rng.uniform(-radius * 0.3, radius * 0.3)
            if self.blocked_for_scatter(x, y, pad=160, allow_water=True):
                continue
            self._add_scatter(
                self.rng.choice(outcrops),
                x, y, self.height_at(x, y) - 45,
                self.rng.uniform(0, 360),
                self.rng.uniform(size[0] * 1.15, size[1] * 1.2),
                tilt=self.rng.uniform(-9, 9),
                collide=collide_outcrops,
                kind="rock",
            )
            placed_outcrops += 1
        for _ in range(count * 4):
            if count <= 0:
                break
            ang = self.rng.uniform(0, math.tau)
            r = radius * (self.rng.random() ** 0.7)
            x = cx + math.cos(ang) * r
            y = cy + math.sin(ang) * r
            if self.blocked_for_scatter(x, y, pad=130, allow_water=True):
                continue
            use_pebble = pebbles and r > radius * 0.65 and self.rng.random() < 0.65
            mesh = self.rng.choice(pebbles if use_pebble else boulders)
            sc = self.rng.uniform(0.7, 1.5) if use_pebble else self.rng.uniform(*size)
            self._add_scatter(
                mesh, x, y, self.height_at(x, y) - (8 if use_pebble else 25),
                self.rng.uniform(0, 360), sc,
                tilt=self.rng.uniform(-12, 12),
                collide=(not use_pebble and sc > 1.25),
                kind="rock",
            )
            count -= 1

    def decorate(self, meshes, count, area, size=(0.8, 1.2), sink=15, clear=900):
        """Legacy uniform scatter helper (kept for compatibility with any external scripts)."""
        places = []
        for _ in range(count * 30):
            if len(places) >= count:
                break
            x, y = self.rng.uniform(area[0], area[1]), self.rng.uniform(area[2], area[3])
            if math.hypot(x, y) < 3000 or self.blocked_for_scatter(x, y, pad=250) \
                    or any(math.dist((x, y), (p[0], p[1])) < clear for p in places):
                continue
            places.append((round(x), round(y), self.height_at(x, y) - sink, round(self.rng.uniform(0, 360)), round(self.rng.uniform(*size), 2)))
        for i, mesh in enumerate(meshes):
            for x, y, z, yaw, sc in places[i::len(meshes)]:
                self._add_scatter(mesh, x, y, z, yaw, sc, collide=False, kind="foliage")

    # -- city blocks -------------------------------------------------------------------------------------------------

    def footprints(self):
        """Everything solid as (x, y, half_x, half_y, yaw), for streets and traffic."""
        return [(b["x"], b["y"], b["bays"] * BAY / 2, b["deep"] * BAY / 2, b["yaw"]) for b in self.buildings] \
            + [(p["x"], p["y"], p["radius"] * 0.7, p["radius"] * 0.7, p["yaw"]) for p in self.props]

    def open_spots(self):
        """The places around the middle that Point Majority can use."""
        free = []
        for ring in (7000, 6000, 5000):
            for step in range(36):
                p = (ring * math.cos(math.tau * step / 36), ring * math.sin(math.tau * step / 36))
                if all(math.dist(p, q) >= 3200 for q in free) and all(math.dist(p, (o["x"], o["y"])) > o["radius"] + 300 for o in self.buildings + self.props):
                    free.append(p)
        return free

    def room_for_block(self, x, y, bays, deep, yaw, keep):
        hx, hy = bays * BAY / 2, deep * BAY / 2
        radius = math.hypot(hx, hy)
        if not self.fits(x, y, radius, gap=-10000):
            return False
        if any(math.dist((x, y), q) <= radius + 300 for q in keep):
            return False
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        edge = [(x + c * i * hx - s * j * hy, y + s * i * hx + c * j * hy) for i in (-1, -0.5, 0, 0.5, 1) for j in (-1, -0.5, 0, 0.5, 1)]
        z = self.height_at(x, y)
        if any(self.height_at(px, py) != z or self.in_waterway(px, py, 150) or self.on_road(px, py, city_life.SIDEWALK - 20) for px, py in edge):
            return False
        if any(not m["hole"] and m["height"] > 200 and math.dist((x, y), (m["x"], m["y"])) < 0.8 * m["r"] + radius for m in self.mounds):
            return False
        if any(math.dist((x, y), (o["x"], o["y"])) < o["r"] + radius for o in self.overhangs):
            return False
        if any(math.dist((x, y), (o["x"], o["y"])) < 0.75 * (radius + o["radius"]) for o in self.buildings + self.props):
            return False
        mine = (x, y, hx + 90, hy + 90, yaw)
        return not any(boxes_meet(mine, other) for other in self.footprints())

    def densify(self, count, storeys, styles, tower=0.0):
        """Lines the streets with buildings, then stands a second row behind, so that the streets read as blocks."""
        keep = self.open_spots()[:5]
        added = 0
        for row in (0, 1):
            spots = []
            for road in self.roads:
                for (x1, y1), (x2, y2) in zip(road["points"], road["points"][1:]):
                    length = math.hypot(x2 - x1, y2 - y1)
                    yaw = math.degrees(math.atan2(y2 - y1, x2 - x1))
                    for k in range(int(length // 700)):
                        for side in (-1, 1):
                            t = (k + 0.5) * 700 / length
                            spots.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, yaw, side, road["width"]))
            self.rng.shuffle(spots)
            for sx, sy, yaw, side, width in spots:
                if added >= count:
                    return added
                bays, deep = self.rng.choice((1, 2, 2, 3)), self.rng.choice((1, 2, 2))
                out = width / 2 + city_life.SIDEWALK + 80 + deep * BAY / 2 + row * (2 * BAY + 250)
                x = sx - math.sin(math.radians(yaw)) * side * out
                y = sy + math.cos(math.radians(yaw)) * side * out
                # The front of a building faces -Y before it is turned, which is toward the street from its right side.
                face = round(yaw if side > 0 else yaw + 180) % 360
                if not (self.room_for_block(x, y, bays, deep, face, keep) and self.room_for_block(-x, -y, bays, deep, (face + 180) % 360, keep)):
                    continue
                if math.hypot(2 * x, 2 * y) < 2 * math.hypot(bays * BAY / 2, deep * BAY / 2) + 300:
                    continue
                high = self.rng.randint(*storeys)
                if self.rng.random() < tower:
                    high += self.rng.randint(5, 8)
                if not self.put_building(x, y, bays, deep, high, self.rng.choice(styles), yaw=face, check=False):
                    continue
                self.clear_scatter(self.buildings[-2:])
                added += 2
        return added

    def clear_scatter(self, buildings):
        """Takes away the trees and rocks that a new building stands on."""
        for b in buildings:
            box = (b["x"], b["y"], b["bays"] * BAY / 2, b["deep"] * BAY / 2, b["yaw"])
            for group in self.scatter:
                group["places"] = [p for p in group["places"] if not city_life.in_box(p[0], p[1], box, 200)]
        self.scatter = [g for g in self.scatter if g["places"]]

    # -- the rules ---------------------------------------------------------------------------------------------------

    def problems(self):
        out = []
        apart = math.dist(*[(s["x"], s["y"]) for s in self.spawns])
        if not 19000 <= apart <= 24000:
            out.append("starts %d m apart" % (apart / 100))
        roofs = [b for b in self.buildings if min(b["bays"], b["deep"]) * BAY >= 1200 and math.hypot(b["x"], b["y"]) <= 20000
                 and not b["ruin"] and b["footprint"] == 0]
        if len(roofs) < 4:
            out.append("%d roofs of 12 x 12 m" % len(roofs))
        if len(self.buildings) + len(self.props) < MIN_DESTRUCTIBLE:
            out.append("only %d things to destroy" % (len(self.buildings) + len(self.props)))
        if not self.ground:
            out.append("no diggable ground")
        # Point Majority looks for places 50 to 70 m from the middle, 32 m apart.
        free = []
        for ring in (7000, 6000, 5000):
            for step in range(36):
                p = (ring * math.cos(math.tau * step / 36), ring * math.sin(math.tau * step / 36))
                if all(math.dist(p, q) >= 3200 for q in free) and all(math.dist(p, (o["x"], o["y"])) > o["radius"] + 300 for o in self.buildings + self.props):
                    free.append(p)
        if len(free) < 4:
            out.append("open ground for only %d locations around the middle" % len(free))
        solid = self.buildings + self.props
        for i, a in enumerate(solid):
            if max(abs(a["x"]), abs(a["y"])) + a["radius"] > self.half:
                out.append("%s outside the walls" % a.get("piece", "building"))
            for b in solid[i + 1:]:
                if math.dist((a["x"], a["y"]), (b["x"], b["y"])) < 0.7 * (a["radius"] + b["radius"]):
                    out.append("overlap at %d, %d (vs %d, %d)" % (a["x"], a["y"], b["x"], b["y"]))
        for s in self.spawns:
            if s["z"] != self.height_at(s["x"], s["y"]):
                out.append("start at the wrong height (%d vs %d)" % (s["z"], self.height_at(s["x"], s["y"])))
        return out

    def size(self):
        side = 2 * self.half
        return "Small" if side <= 25000 else "Medium" if side <= 50000 else "Large"

    def level(self):
        return self._level_path or ("/Game/ColossusRising/%s/Maps/%s" % (self.id, self.id))

    def ini_line(self):
        e, metres = self.entry, 2 * self.half // 100
        return ('+Maps=(MapId="%s",DisplayName="%s",Archetype="%s",Blurb="%s",SizeLabel="%d m x %d m",Size=%s,Theme=%s,Level="%s.%s",Preview="/Game/ColossusRising/UI/Maps/T_Map_%s.T_Map_%s"%s)'
                % (self.id, e["name"], e["archetype"], e["blurb"], metres, metres, self.size(), e["theme"], self.level(), self.id,
                   self.id, self.id, ",bDLC=True" if self.id in DLC else ""))


# -- Verified asset palettes -----------------------------------------------------------------------------------------
# A sky is (sun pitch, sun yaw, sun lux, sun colour, fog density, fog colour). Surfaces are names of VST_Env_ assets.

SUN = (1.0, 0.96, 0.9)
TREE_CANOPY = "/Game/ColossusRising/Kits/Foliage_Tree/Canopy/"
TREE_EVERGREEN = "/Game/ColossusRising/Kits/Foliage_Tree/Evergreen/"
TREE_ORNAMENTAL = "/Game/ColossusRising/Kits/Foliage_Tree/Ornamental/"
TREE_RIPARIAN = "/Game/ColossusRising/Kits/Foliage_Tree/Riparian/"
ROCK_OUTCROPS = "/Game/ColossusRising/Kits/Foliage_Rock/Outcrops/"
ROCK_BOULDERS = "/Game/ColossusRising/Kits/Foliage_Rock/Boulders/"
ROCK_PEBBLES = "/Game/ColossusRising/Kits/Foliage_Rock/Pebbles/"
FOREST = "/Game/MWBroadleafForest/Meshes/"

OAK_CORE = [
    TREE_CANOPY + "SM_TR_BlackOak_Mature_A",
    TREE_CANOPY + "SM_TR_BlackOak_Mature_B",
    TREE_CANOPY + "SM_TR_BurOak_Mature_A",
    TREE_CANOPY + "SM_TR_NorthernRedOak_Mature_A",
    TREE_CANOPY + "SM_TR_AmericanBeech_Mature_A",
]
OAK_EDGE = [
    TREE_CANOPY + "SM_TR_BlackOak_Young",
    TREE_CANOPY + "SM_TR_BurOak_Young",
    TREE_CANOPY + "SM_TR_AmericanElm_Young",
    TREE_CANOPY + "SM_TR_BlackOak_Dead",
    TREE_ORNAMENTAL + "SM_TR_EasternRedbud_Mature_A",
]
PINE_CORE = [
    TREE_EVERGREEN + "SM_TR_EasternWhitePine_Mature_A",
    TREE_EVERGREEN + "SM_TR_EasternWhitePine_Old",
    TREE_EVERGREEN + "SM_TR_EasternHemlock_Mature_A",
    TREE_EVERGREEN + "SM_TR_EasternRedCedar_Mature_A",
]
PINE_EDGE = [
    TREE_EVERGREEN + "SM_TR_EasternWhitePine_Young",
    TREE_EVERGREEN + "SM_TR_EasternRedCedar_Young",
    TREE_EVERGREEN + "SM_TR_EasternHemlock_Young",
]
RIPARIAN_TREES = [
    TREE_RIPARIAN + "SM_TR_AmericanSycamore_Mature_A",
    TREE_RIPARIAN + "SM_TR_AmericanSycamore_Young",
    TREE_RIPARIAN + "SM_TR_BlackWillow_Mature_A",
]
MEDITERRANEAN_CORE = [
    TREE_EVERGREEN + "SM_TR_EasternRedCedar_Mature_A",
    TREE_EVERGREEN + "SM_TR_EasternRedCedar_Old",
    TREE_ORNAMENTAL + "SM_TR_SouthernMagnolia_Mature_A",
]
MEDITERRANEAN_EDGE = [
    TREE_EVERGREEN + "SM_TR_EasternRedCedar_Young",
    TREE_ORNAMENTAL + "SM_TR_Crabapple_Mature_A",
    TREE_ORNAMENTAL + "SM_TR_Serviceberry_Young",
]
DEAD_TREES = [
    TREE_CANOPY + "SM_TR_BlackOak_Dead",
    TREE_CANOPY + "SM_TR_AmericanElm_Dead",
    TREE_CANOPY + "SM_TR_BitternutHickory_Dead",
]

BASALT_OUTCROPS = [ROCK_OUTCROPS + "SM_RK_ExposedBedrock_A", ROCK_OUTCROPS + "SM_RK_ExposedBedrock_B"]
LIMESTONE_OUTCROPS = [ROCK_OUTCROPS + "SM_RK_LimestoneOutcrop_A", ROCK_OUTCROPS + "SM_RK_LimestoneOutcrop_B"]
MOSSY_OUTCROPS = [ROCK_OUTCROPS + "SM_RK_LimestoneOutcrop_Mossy", ROCK_OUTCROPS + "SM_RK_ExposedBedrock_Mossy"]
SANDSTONE_OUTCROPS = [ROCK_OUTCROPS + "SM_RK_SandstoneLedge_A", ROCK_OUTCROPS + "SM_RK_SandstoneLedge_B"]
CREEK_ROCKS = [ROCK_OUTCROPS + "SM_RK_ErodedCreekBankRock_A", ROCK_OUTCROPS + "SM_RK_ErodedCreekBankRock_B"]

DARK_BOULDERS = [ROCK_BOULDERS + "SM_RK_GlacialErratic_A", ROCK_BOULDERS + "SM_RK_GlacialErratic_B"]
MOSSY_BOULDERS = [ROCK_BOULDERS + "SM_RK_MossyBoulder_A", ROCK_BOULDERS + "SM_RK_MossyBoulder_B", ROCK_BOULDERS + "SM_RK_MossyBoulder_Mossy"]
LIMESTONE_BOULDERS = [ROCK_BOULDERS + "SM_RK_LimestoneBoulder_A", ROCK_BOULDERS + "SM_RK_LimestoneBoulder_B"]
SANDSTONE_BOULDERS = [ROCK_BOULDERS + "SM_RK_SandstoneBoulder_A", ROCK_BOULDERS + "SM_RK_SandstoneBoulder_B"]

RIVER_PEBBLES = [ROCK_PEBBLES + "SM_RK_RiverPebble_A", ROCK_PEBBLES + "SM_RK_RiverPebble_B"]
CREEK_PEBBLES = [ROCK_PEBBLES + "SM_RK_CreekPebble_A", ROCK_PEBBLES + "SM_RK_CreekPebble_B"]
GRAVEL = [ROCK_PEBBLES + "SM_RK_AngularGravel_A", ROCK_PEBBLES + "SM_RK_AngularGravel_B"]

CARS = ["VH_CompactSedan_Factory_Static", "VH_Minivan_Factory_Static", "VH_DeliveryTruck_Factory_Static", "VH_CityBus_Factory_Static"]
BOXES = ["PK_Container_20ft_Standard_%s_Closed" % c for c in ("Blue", "Gray", "Green", "Orange")]


# -- The nine overhauled arenas --------------------------------------------------------------------------------------

def volcanic_forge():
    a = Arena(
        "VolcanicForge", "VOLCANIC FORGE", "Forge Over Lava Channels",
        "Basalt forge islands carved apart by glowing magma rivers, linked by industrial slag bridges and furnace yards.",
        "Industrial", 14000, 10500, ("GraniteRock", "WastelandRoughSoil", "WastelandClay"),
        (-18, -60, 3.2, (1.0, 0.52, 0.32), 0.018, (0.24, 0.09, 0.05)),
        fluid={"z": 120, "color": (0.04, 0.006, 0.0), "glow": (1.25, 0.19, 0.01), "kind": "lava"},
        spawn_z=350,
    )
    # Main land islands with organic lava river channels slicing between them.
    a.terrace(0, 0, 10600, 7200, 350)
    a.terrace(0, -9600, 13400, 10400, 350)
    a.terrace(9600, 0, 8400, 7600, 350)
    a.terrace(9800, -9600, 7600, 8800, 350)
    a.terrace(-9800, -9600, 7600, 8800, 350)

    # Organic volcanic rim ridges framing the outer vista + flank lava-tube caves & basalt overhangs.
    a.ridge([(-13200, -12500), (-13400, -4500), (-12800, 3800), (-12200, 12500)], 2800, 1800, surface=1)
    a.ridge([(12800, -12200), (13200, -3500), (13000, 5200), (12400, 12200)], 2800, 1650, surface=1)
    a.cave([(-12400, -6800, 620), (-13200, -4200, 680), (-12600, -1400, 620)], radius=650, surface=1, name="WestLavaTube")
    a.cave([(12400, 1400, 620), (13100, 4200, 680), (12400, 6800, 620)], radius=650, surface=1, name="EastLavaTube")
    a.overhang(-11800, 1600, 1250, radius=1500, thickness=420, surface=0, mirror=True, name="BasaltLedge")

    # Winding magma channels carved along the island gaps.
    a.waterway([(-13800, -4100), (-7200, -4300), (-4200, -3700), (0, -4400), (5400, -3900), (13800, -4200)],
               width=1300, depth=340, bed_surface=2, bank_rocks=BASALT_OUTCROPS, bank_pebbles=GRAVEL)
    a.waterway([(-13800, 4200), (-6000, 3800), (0, 4300), (5600, 3800), (13800, 4200)],
               width=1300, depth=340, bed_surface=2, bank_rocks=BASALT_OUTCROPS, bank_pebbles=GRAVEL)

    # Industrial slag roads & bridge crossings (3-lane flow: central highway + east/west flank bridges).
    a.road([(0, -11000), (0, -4400), (0, 0), (0, 4300), (0, 11000)], width=1050, kind="industrial", markings=True, name="MainCauseway")
    a.road([(-9600, -9200), (-9200, -4100), (-8600, 0), (-9200, 4100), (-9600, 9200)], width=850, kind="industrial", markings=False, name="WestFlank")
    a.road([(9600, -9200), (9200, -4100), (8800, 0), (9200, 4100), (9600, 9200)], width=850, kind="industrial", markings=False, name="EastFlank")
    a.road([(-9600, -9200), (-4200, -8800), (4200, -8800), (9600, -9200)], width=800, kind="industrial", markings=False, name="SouthYardRoad")
    a.road([(-9600, 9200), (-4200, 8800), (4200, 8800), (9600, 9200)], width=800, kind="industrial", markings=False, name="NorthYardRoad")

    a.style("basalt", "M_BuildingConcrete", (0.06, 0.05, 0.05), 0.3)
    a.style("iron", "M_BuildingMetal", (0.18, 0.08, 0.05), 0.5)
    a.style("slag", "M_BuildingConcrete", (0.13, 0.11, 0.10), 0.25)

    # Coherent foundry clusters on south & north industrial yards.
    a.cluster(-4200, -7600, "iron", [
        (0, 0, 2, 2, 7), (1900, -400, 2, 2, 4, {"style": "basalt"}), (-1800, 400, 2, 2, 3, {"style": "slag"}),
    ], yaw=8, mirror=True)
    # East & west flank smelter compounds.
    a.cluster(9800, -7600, "iron", [
        (0, 0, 2, 2, 10), (-1500, -1800, 2, 2, 5, {"style": "basalt"}),
    ], yaw=-6, mirror=True)
    a.cluster(-9800, -7600, "basalt", [
        (0, 0, 2, 2, 6), (1600, -1800, 2, 1, 9, {"style": "iron"}),
    ], yaw=5, mirror=True)
    # Central flank forge watch-towers breaking long sniper sightlines.
    a.cluster(8600, 0, "basalt", [
        (0, 0, 3, 2, 8), (0, -2100, 2, 2, 5, {"style": "iron"}),
    ], yaw=0, mirror=True)

    # Contextual industrial props (pipe racks & container stacks beside roads).
    a.prop_line("PK_Bulk_PipeRack_12m", (-5600, -11600), (-3000, -11600), 2, 600, yaw=0, mirror=True)
    a.prop_line(BOXES[3], (3200, -11600), (5400, -11600), 3, 350, yaw=90, mirror=True)
    a.put_prop("PK_Bulk_GrainSilo_10m", 7800, -11600, 680, yaw=0, mirror=True)

    # Layered basalt rock formations & charred snags around perimeter.
    for rx, ry, rad in ((-11600, -2200, 1700), (11800, 2400, 1800), (-6400, 6200, 1500), (6600, -6000, 1400), (-11200, 11200, 2000), (11200, -11200, 2000)):
        a.rock_feature(rx, ry, rad, BASALT_OUTCROPS, DARK_BOULDERS, GRAVEL, count=14, size=(0.85, 1.85))
    a.foliage_cluster(-12200, -6800, 1400, 6, DEAD_TREES, size=(0.8, 1.2))
    a.foliage_cluster(12200, 6800, 1400, 6, DEAD_TREES, size=(0.8, 1.2))
    return a


def desert_canyon():
    a = Arena(
        "DesertCanyon", "DESERT CANYON", "Sandstone Canyon",
        "A winding dry river canyon cut beneath layered sandstone walls, with desert wash roads, mesa clusters, and a crashed airliner.",
        "Ruins", 15000, 11000, ("WastelandSand", "Sandstone", "SandstoneGravel"),
        (-40, -32, 9.5, (1.0, 0.86, 0.66), 0.011, (0.55, 0.38, 0.22)),
    )
    # Layered canyon walls in organic steps.
    a.terrace(12600, 0, 5000, 30000, 1400, 1)
    a.terrace(13800, 0, 2600, 30000, 2800, 1)
    a.ridge([(-11200, -13500), (-10600, -6000), (-11400, 1000), (-10800, 7500), (-11400, 13500)], 2400, 950, surface=1)
    a.ridge([(11000, -13500), (10400, -5200), (11200, 2200), (10600, 8200), (11200, 13500)], 2400, 900, surface=1)
    # Sandstone flank caves carved through the canyon walls + dramatic overhead ledges.
    a.cave([(10400, -4200, 600), (11800, -1800, 660), (10400, 800, 600)], radius=680, surface=1, name="EastCanyonTunnel")
    a.cave([(-10200, -1200, 580), (-11200, 1800, 640), (-10400, 4800, 580)], radius=650, surface=1, name="WestCanyonTunnel")
    a.overhang(9800, -7600, 1350, radius=1850, thickness=460, surface=1, mirror=True, name="CanyonArchLedge")

    # Dry arroyo / seasonal canyon wash cutting diagonally across mid-map.
    a.waterway([(-10500, 5600), (-5800, 3400), (-1800, 1400), (2400, -1600), (6200, -3200), (10500, -5400)],
               width=1400, depth=170, bed_surface=2, bank_rocks=SANDSTONE_OUTCROPS, bank_pebbles=GRAVEL)

    # Desert supply road network & crash-site access trail.
    a.road([(0, -11600), (-1400, -6200), (0, 0), (1400, 6200), (0, 11600)], width=950, kind="dirt", markings=False, name="CanyonTrail")
    a.road([(-8000, -9000), (-7800, -2500), (-7200, 4200), (-7800, 9500)], width=750, kind="dirt", markings=False, name="WestWashTrack")
    a.road([(8000, -9000), (7600, -3000), (7200, 3800), (7800, 9500)], width=750, kind="dirt", markings=False, name="EastLedgeTrack")

    a.style("sandstone", "M_BuildingConcrete", (0.58, 0.31, 0.17), 0.0)
    a.style("mesa_red", "M_BuildingConcrete", (0.46, 0.22, 0.13), 0.0)

    # Sandstone spire & ruin clusters framing the 3 canyon lanes.
    a.cluster(4600, -5200, "sandstone", [
        (0, 0, 2, 2, 8), (1800, -1200, 1, 1, 10, {"style": "mesa_red"}), (-1500, -1600, 2, 1, 5),
    ], yaw=14, mirror=True)
    a.cluster(-5400, -7600, "mesa_red", [
        (0, 0, 2, 2, 7), (1600, 1300, 1, 1, 9, {"style": "sandstone"}), (-1700, 1000, 2, 2, 4),
    ], yaw=-18, mirror=True)
    a.cluster(7400, -9200, "sandstone", [
        (0, 0, 2, 2, 6), (-1400, 1700, 1, 1, 8, {"style": "mesa_red"}),
    ], yaw=6, mirror=True)

    # Crashed airliner landmark on the south-west approach + supply trucks.
    a.put_prop("AK_Airliner_NarrowBody", -3800, -12000, 2000, 24, mirror=False)
    a.put_prop("VH_DumpTruck_Factory_Static", 3600, -10800, 480, yaw=18, mirror=False)
    a.put_prop("VH_TankerTruck_Factory_Static", -3400, 11400, 500, yaw=-20, mirror=False)
    a.put_prop("PK_Bulk_AggregatePile_Small", 5800, -11800, 680, yaw=0, mirror=True)

    # Dramatic sandstone rock outcrops & boulder fields along canyon rim and wash.
    for rx, ry, rad in (
        (-8600, -3200, 1800), (8600, 3200, 1800), (-3600, 5200, 1500), (3600, -1800, 1400),
        (-9200, 8800, 2000), (9200, -8800, 2000), (-6400, -12600, 1700), (6400, 12600, 1700),
    ):
        a.rock_feature(rx, ry, rad, SANDSTONE_OUTCROPS, SANDSTONE_BOULDERS, GRAVEL, count=16, size=(0.9, 2.2))
    # Sparse hardy cedar clusters near the dry wash pockets.
    for fx, fy in ((-8800, 4600), (8800, -4600), (-4800, 8600), (4800, -8600)):
        a.foliage_cluster(fx, fy, 1100, 5, [TREE_EVERGREEN + "SM_TR_EasternRedCedar_Mature_A"], DEAD_TREES, size=(0.6, 0.95), ground_rocks=SANDSTONE_BOULDERS)
    return a


def island_cove():
    a = Arena(
        "IslandCove", "ISLAND COVE", "Ruins, Wrecks and a Beach City",
        "A lush tropical bay ringed by a coastal road, hotel district on the east shore, stone ruins on the west headland, and dense jungle groves.",
        "Ruins", 17500, 10800, ("WastelandSand", "ForestMoss", "ForestStones"),
        (-52, -140, 10.5, SUN, 0.004, (0.45, 0.62, 0.78)),
        fluid={"z": 110, "color": (0.01, 0.17, 0.19), "glow": None, "kind": "water"},
        spawn_z=300,
    )
    a.terrace(0, -12800, 26000, 8200, 300)
    a.terrace(12000, 0, 9200, 18200, 300, mirror=False)
    a.terrace(-12000, 0, 9200, 18200, 600, 2, mirror=False)

    # Organic volcanic green ridges backing both shores.
    a.ridge([(15200, -14000), (16000, -5000), (15600, 4500), (15000, 13800)], 3800, 2300, surface=1)
    a.ridge([(-15200, -13500), (-15800, -4500), (-15400, 5000), (-14800, 13500)], 3600, 2100, surface=1)
    # Sea/jungle grottos inside both ridges + cliff overhangs over the coves.
    a.cave([(-14400, -3200, 780), (-15400, 0, 840), (-14400, 3200, 780)], radius=700, surface=2, name="WestSeaGrotto")
    a.overhang(13800, -7200, 1450, radius=1800, thickness=480, surface=2, mirror=True, name="CoveCliffOverhang")

    # Tidal stream cutting through the bay behind the east beach & west ruins.
    a.waterway([(-1400, -8600), (400, -2800), (-900, 2600), (1100, 8600)],
               width=1800, depth=260, bed_surface=2, bank_rocks=MOSSY_OUTCROPS, bank_pebbles=RIVER_PEBBLES)

    # Coastal ring highway connecting both beaches, hotel avenue, and headland ruin path.
    a.road([(0, -11200), (6200, -11200), (10400, -9000), (10400, 0), (10400, 9000), (6200, 11200), (0, 11200)],
           width=950, kind="asphalt", markings=True, name="BeachBoulevard")
    a.road([(0, -11200), (-6200, -11200), (-10600, -9000), (-10600, 0), (-10600, 9000), (-6200, 11200), (0, 11200)],
           width=800, kind="cobble", markings=False, name="RuinHeadlandTrail")
    a.road([(0, -11200), (0, 0), (0, 11200)], width=850, kind="cobble", markings=False, name="BayCauseway")

    a.style("hotel", "M_BuildingConcrete", (0.86, 0.79, 0.67), 0.85)
    a.style("resort", "M_BuildingConcrete", (0.76, 0.70, 0.60), 0.75)
    a.style("old_stone", "M_BuildingConcrete", (0.31, 0.31, 0.25), 0.6)
    a.style("rust", "M_BuildingMetal", (0.20, 0.07, 0.03), 0.1)

    # East shore: lively coastal hotel city cluster (asymmetric vs. west ruins!).
    a.cluster(12600, -4200, "hotel", [
        (0, 0, 2, 3, 10), (0, 2400, 2, 2, 7, {"style": "resort"}), (0, -2400, 2, 2, 5, {"style": "resort"}),
    ], yaw=0, mirror=False)
    a.cluster(12600, 4200, "hotel", [
        (0, 0, 2, 3, 9), (0, -2300, 2, 2, 6, {"style": "resort"}), (0, 2300, 2, 2, 4, {"style": "resort"}),
    ], yaw=0, mirror=False)

    # West headland: ancient crumbling temple & stone ruin cluster.
    a.cluster(-12600, -3400, "old_stone", [
        (0, 0, 2, 3, 4, {"ruin": 0.45, "lost": 0.25}),
        (0, 2600, 2, 2, 3, {"ruin": 0.5, "lost": 0.3}),
        (0, -2600, 2, 2, 3, {"ruin": 0.4, "lost": 0.2}),
    ], yaw=12, mirror=False)
    a.cluster(-12600, 3800, "old_stone", [
        (0, 0, 3, 2, 5, {"ruin": 0.45, "lost": 0.25}),
        (-200, -2400, 2, 2, 3, {"ruin": 0.5, "lost": 0.25}),
    ], yaw=-10, mirror=False)

    # Sunken wreck hulls in the shallow cove as cover & sightline breakers.
    a.towers([(3200, -5200)], 6, 1, 2, "rust")
    a.towers([(-4400, -2600)], 2, 2, 3, "rust")

    # Contextual beach vehicles & shoreline cargo.
    a.prop_line("VH_CompactSedan_Factory_Static", (4600, -12400), (7400, -12400), 3, 350, yaw=0, mirror=False)
    a.prop_line("VH_Minivan_Factory_Static", (4600, 12400), (6800, 12400), 2, 380, yaw=180, mirror=False)
    a.put_prop("PK_Bulk_AggregatePile_Small", -9200, -12800, 680, yaw=15, mirror=True)

    # Lush tropical/broadleaf foliage clusters along the ridges and coves.
    for fx, fy, rad, cnt in (
        (14600, -9800, 2200, 18), (14600, 9800, 2200, 18),
        (-14600, -9800, 2200, 18), (-14600, 9800, 2200, 18),
        (-8600, -14200, 2000, 14), (8600, 14200, 2000, 14),
        (-8600, 14200, 1800, 12), (8600, -14200, 1800, 12),
    ):
        a.foliage_cluster(fx, fy, rad, cnt, OAK_CORE, OAK_EDGE, size=(0.8, 1.3), ground_rocks=MOSSY_BOULDERS)
    # Volcanic cove boulder outcrops along headlands.
    for rx, ry, rad in ((-8800, -6800, 1600), (-8800, 6800, 1600), (8400, -6800, 1400), (8400, 6800, 1400)):
        a.rock_feature(rx, ry, rad, MOSSY_OUTCROPS, MOSSY_BOULDERS, RIVER_PEBBLES, count=12, size=(0.75, 1.65))
    return a


def aegean_town():
    a = Arena(
        "AegeanTown", "AEGEAN TOWN", "White Town on a Hill",
        "Whitewashed Mediterranean hillside villages connected by stone-paved streets, cypress groves, and a harbour promenade leading to a marble temple.",
        "City", 13500, 10500, ("SandstoneGround", "SandstoneGravel", "Sandstone"),
        (-48, -110, 10.5, SUN, 0.003, (0.42, 0.62, 0.88)),
        fluid={"z": 80, "color": (0.005, 0.08, 0.24), "glow": None, "kind": "water"},
    )
    a.terrace(0, 850, 27000, 25300, 150, 0, mirror=False)
    for s in a.spawns:
        s["z"] = 150
    for x, width, top in ((6800, 4400, 300), (10000, 4000, 700), (12300, 2400, 1100)):
        a.terrace(x, 0, width, 17000, top, 0)

    # Cobblestone harbour promenade & hillside ring streets.
    a.road([(0, -10800), (0, 0), (0, 10800)], width=950, kind="cobble", markings=False, name="HarbourPromenade")
    a.road([(-4200, -9800), (-4200, -3200), (-4200, 3200), (-4200, 9800)], width=700, kind="cobble", markings=False, name="WestVillageStreet")
    a.road([(4200, -9800), (4200, -3200), (4200, 3200), (4200, 9800)], width=700, kind="cobble", markings=False, name="EastHillStreet")
    a.road([(-4200, -6800), (0, -6800), (4200, -6800)], width=650, kind="cobble", markings=False, name="SouthCross")
    a.road([(-4200, 6800), (0, 6800), (4200, 6800)], width=650, kind="cobble", markings=False, name="NorthCross")

    a.style("white", "M_BuildingConcrete", (0.93, 0.91, 0.86), 0.55)
    a.style("blue", "M_BuildingConcrete", (0.05, 0.16, 0.48), 0.2)
    a.style("marble", "M_BuildingConcrete", (0.82, 0.78, 0.70), 0.7)

    # Acropolis marble temple & domed church landmarks.
    a.towers([(10000, -5200)], 4, 3, 3, "marble")
    a.towers([(3000, -4800)], 3, 2, 3, "white")
    a.towers([(12200, 1500), (6800, -7000)], 1, 1, 8, "blue")

    # Tight whitewashed village blocks along the tiered terraces.
    for cy in (-5600, -1400, 2800, 6400):
        a.cluster(6800, cy, "white", [
            (0, 0, 2, 2, 2), (0, 1450, 1, 2, 3), (-900, -1350, 2, 1, 2),
        ], yaw=0, mirror=True, gap=140)
    a.cluster(10000, 1800, "white", [
        (0, 0, 2, 2, 2), (0, 1750, 2, 1, 3),
    ], yaw=0, mirror=True, gap=150)

    # Small harbourside shops framing the promenade.
    a.cluster(-2400, -8200, "white", [
        (0, 0, 2, 1, 2), (0, -1350, 1, 2, 2),
    ], yaw=0, mirror=True, gap=150)

    # Mediterranean olive/cypress-style groves & limestone cliff outcrops.
    for fx, fy, rad, cnt in (
        (-8800, -8800, 2100, 14), (-8800, 8800, 2100, 14),
        (-9600, -2400, 1800, 11), (-9600, 2400, 1800, 11),
        (11800, -10800, 1600, 9), (11800, 10800, 1600, 9),
    ):
        a.foliage_cluster(fx, fy, rad, cnt, MEDITERRANEAN_CORE, MEDITERRANEAN_EDGE, size=(0.55, 0.95), ground_rocks=LIMESTONE_BOULDERS)
    for rx, ry, rad in ((-11600, -5600, 1500), (11600, 5600, 1500), (-7400, -11200, 1300), (7400, 11200, 1300)):
        a.rock_feature(rx, ry, rad, LIMESTONE_OUTCROPS, LIMESTONE_BOULDERS, CREEK_PEBBLES, count=10, size=(0.65, 1.35))
    return a


def oil_rig():
    a = Arena(
        "OilRig", "OIL RIG", "Platforms at Sea",
        "Heavy offshore steel decks bridged above open ocean, lined with pipe racks, container yards, cranes, and a towering derrick.",
        "Industrial", 12500, 10000, ("WastelandMud", "WastelandClay", "WastelandDirt"),
        (-30, -100, 5.5, (0.85, 0.9, 1.0), 0.012, (0.25, 0.32, 0.40)),
        fluid={"z": 450, "color": (0.006, 0.032, 0.048), "glow": None, "kind": "water"},
        spawn_z=900,
    )
    a.terrace(0, 0, 8200, 7200, 900)
    a.terrace(0, -8600, 9400, 6600, 900)
    a.terrace(0, -4500, 2000, 2400, 900, 1)
    a.terrace(8200, -8600, 4200, 4600, 900)
    a.terrace(5600, -8600, 1800, 1600, 900, 1)

    # Industrial grated walkways & steel deck bridges (explicit destructible truss spans between offshore platforms!).
    a.road([(0, -10200), (0, -4500), (0, 0), (0, 4500), (0, 10200)], width=1050, kind="steel", markings=True, name="MainDeckBridge")
    a.road([(0, -8600), (5600, -8600), (8200, -8600)], width=850, kind="steel", markings=False, name="SouthSiloBridge")
    a.road([(0, 8600), (-5600, 8600), (-8200, 8600)], width=850, kind="steel", markings=False, name="NorthSiloBridge")
    a.bridge(0, -5600, 0, -3400, width=1200, style="steel_truss", z=900, pier_depth=620, name="SouthDeckSpan")
    a.bridge(0, 3400, 0, 5600, width=1200, style="steel_truss", z=900, pier_depth=620, name="NorthDeckSpan")
    a.bridge(4500, -8600, 6500, -8600, width=1000, style="steel_truss", z=900, pier_depth=620, name="SouthSiloSpan")
    a.bridge(-6500, 8600, -4500, 8600, width=1000, style="steel_truss", z=900, pier_depth=620, name="NorthSiloSpan")

    a.style("deck", "M_BuildingMetal", (0.56, 0.31, 0.03), 0.2)
    a.style("steel", "M_BuildingMetal", (0.14, 0.15, 0.17), 0.35)

    # Rig superstructures & derrick cluster.
    a.cluster(2900, -1900, "steel", [(0, 0, 2, 2, 4)], yaw=0, mirror=True)
    a.cluster(3000, -7000, "deck", [(0, 0, 2, 2, 3)], yaw=0, mirror=True)
    a.cluster(-3000, -10100, "deck", [(0, 0, 2, 2, 3)], yaw=0, mirror=True)
    a.towers([(8600, -8800)], 2, 2, 12, "steel")

    # Organized container stacks & tank farm.
    a.prop_line(BOXES[0], (-3800, -6400), (-2000, -6400), 3, 350, yaw=90, mirror=True)
    a.prop_line(BOXES[3], (1800, -10600), (3600, -10600), 3, 350, yaw=0, mirror=True)
    a.put_prop("PK_Bulk_GrainSilo_10m", 7800, -10100, 680, yaw=0, mirror=True)
    a.put_prop("PK_Bulk_PipeRack_12m", 6000, -7200, 600, yaw=90, mirror=True)
    return a


def rocket_launch_complex():
    a = Arena(
        "RocketLaunch", "ROCKET LAUNCH COMPLEX", "Twin Launch Pads",
        "Twin launch pads connected by wide concrete crawlerways, framed by assembly halls, fuel tank farms, and drainage canals.",
        "Industrial", 16000, 11000, ("WastelandDirt", "WastelandRoughSoil", "WastelandClay"),
        (-38, -75, 9.5, SUN, 0.005, (0.5, 0.56, 0.64)),
    )
    a.terrace(9000, -5000, 5800, 5800, 250, 1)
    # Perimeter drainage berms.
    a.ridge([(-14400, -12000), (-14800, 0), (-14200, 12000)], 2200, 1100, surface=1)
    a.ridge([(14400, -12000), (14800, 0), (14200, 12000)], 2200, 1100, surface=1)

    # Spaceport drainage canal running safely off the main crawlerway.
    a.waterway([(-14000, 6200), (-8200, 6800), (-4200, 5200), (1200, 6800), (6200, 6200), (14000, 6200)],
               width=950, depth=210, bed_surface=2, bank_rocks=CREEK_ROCKS, bank_pebbles=GRAVEL)

    # Wide crawlerway connecting the assembly hall directly to the twin launch pads.
    a.road([(-8500, -8000), (-3000, -6800), (3500, -5400), (9000, -5000)], width=1350, kind="concrete", markings=True, name="SouthCrawlerway")
    a.road([(8500, 8000), (3000, 6800), (-3500, 5400), (-9000, 5000)], width=1350, kind="concrete", markings=True, name="NorthCrawlerway")
    a.road([(0, -11400), (0, 0), (0, 11400)], width=1000, kind="asphalt", markings=True, name="ServiceSpine")

    a.style("rocket", "M_BuildingMetal", (0.86, 0.86, 0.84), 0.0)
    a.style("gantry", "M_BuildingMetal", (0.48, 0.07, 0.03), 0.9)
    a.style("assembly", "M_BuildingConcrete", (0.56, 0.58, 0.60), 0.25)

    # Launch pad cluster (rocket + service gantry).
    a.towers([(9000, -5000)], 1, 1, 16, "rocket")
    a.towers([(9000, -3200)], 1, 1, 17, "gantry")
    # Vehicle assembly complex.
    a.cluster(-8500, -8000, "assembly", [
        (0, 0, 5, 4, 10), (0, -4000, 2, 2, 4),
    ], yaw=0, mirror=True)
    a.towers([(4200, -8800)], 2, 2, 4, "assembly")

    # Fuel tank farm & pipe rack lines.
    a.prop_line("PK_Bulk_GrainSilo_10m", (-5600, -12400), (-2000, -12400), 3, 680, yaw=0, mirror=True)
    a.prop_line("PK_Bulk_PipeRack_12m", (2200, -12400), (7400, -12400), 4, 650, yaw=0, mirror=True)
    a.prop_line("VH_TankerTruck_Factory_Static", (-4800, -9600), (-2800, -9600), 2, 480, yaw=18, mirror=True)
    a.put_prop("VH_DumpTruck_Factory_Static", 3000, -10400, 480, yaw=0, mirror=True)

    # Sparse coastal-plain pine clusters outside the security perimeter.
    for fx, fy in ((-12800, -11800), (12800, 11800), (-12800, 11800), (12800, -11800)):
        a.foliage_cluster(fx, fy, 1700, 10, PINE_CORE, PINE_EDGE, size=(0.75, 1.15), ground_rocks=DARK_BOULDERS)
    return a


def frozen_harbour():
    a = Arena(
        "FrozenHarbour", "FROZEN HARBOUR", "Ice and Wrecks",
        "An arctic industrial port of concrete quays, frozen shipping canals, stacked container yards, and wrecked hulls trapped in pack ice.",
        "Industrial", 14500, 10800, ("WastelandMud", "GraniteRock", "WastelandClay"),
        (-14, -130, 3.8, (0.75, 0.84, 1.0), 0.018, (0.36, 0.44, 0.54)),
        fluid={"z": 60, "color": (0.46, 0.57, 0.65), "glow": None, "kind": "ice"},
        spawn_z=350,
    )
    a.terrace(0, -11600, 26800, 5600, 350, 1)
    a.terrace(11000, 0, 6800, 18200, 350, 1)

    # Shipping canal running diagonally between the wrecked hulls.
    a.waterway([(-8600, -6400), (-2400, -1200), (2400, 1200), (8600, 6400)],
               width=2400, depth=260, bed_surface=0, bank_rocks=DARK_BOULDERS)

    # Harbour rail/road loop along the quays + two destructible port bridges across the frozen canal.
    a.road([(-11000, -10800), (0, -10800), (10400, -10800), (10400, 0), (10400, 10800)], width=900, kind="concrete", markings=True, name="SouthEastQuay")
    a.road([(11000, 10800), (0, 10800), (-10400, 10800), (-10400, 0), (-10400, -10800)], width=900, kind="concrete", markings=True, name="NorthWestQuay")
    a.road([(-10400, -3200), (0, 0), (10400, 3200)], width=850, kind="steel", markings=False, bridge_style="steel_truss", name="HarbourCrossBridge")

    a.style("rust", "M_BuildingMetal", (0.21, 0.07, 0.03), 0.15)
    a.style("frost", "M_BuildingConcrete", (0.64, 0.70, 0.76), 0.5)

    # Quay warehouse & office clusters.
    a.cluster(9800, -5200, "frost", [(0, 0, 3, 3, 4), (0, 2800, 2, 2, 3)], yaw=0, mirror=True)
    a.cluster(9800, 2800, "frost", [(0, 0, 3, 3, 4)], yaw=0, mirror=True)

    # Wrecked ship hulls frozen in the bay.
    a.towers([(3200, -5200)], 6, 2, 2, "rust")
    a.towers([(-4600, -2400)], 2, 2, 3, "rust")

    # Container stacks & port silos aligned neatly to the quay.
    a.prop_line(BOXES[0], (-8400, -12400), (-4800, -12400), 4, 350, yaw=0, mirror=True)
    a.prop_line(BOXES[2], (3600, -12400), (6600, -12400), 3, 350, yaw=0, mirror=True)
    a.put_prop("PK_Bulk_GrainSilo_10m", 11800, -8200, 680, yaw=0, mirror=True)

    # Glacial erratics & snow-dusted rock shelves along harbour edge.
    for rx, ry, rad in ((-12800, -8800, 1700), (12800, 8800, 1700), (-12600, 7400, 1500), (12600, -7400, 1500)):
        a.rock_feature(rx, ry, rad, BASALT_OUTCROPS, DARK_BOULDERS, GRAVEL, count=14, size=(0.85, 1.8))
    return a


def neon_rooftops():
    a = Arena(
        "NeonRooftops", "NEON ROOFTOPS", "Night City Towers",
        "Rain-slick downtown blocks connected by wide neon avenues, side alleys, and towering skyscraper clusters lit in magenta and cyan.",
        "City", 13000, 10500, ("WastelandClay", "WastelandDirt", "WastelandRoughSoil"),
        (-35, -20, 0.7, (0.45, 0.56, 1.0), 0.016, (0.06, 0.02, 0.14)),
    )
    # Clean downtown arterial avenues & cross-streets.
    a.road([(0, -11800), (0, 0), (0, 11800)], width=1100, kind="asphalt", markings=True, name="CentralAvenue")
    a.road([(-6400, -11800), (-6400, 0), (-6400, 11800)], width=850, kind="asphalt", markings=True, name="WestAvenue")
    a.road([(6400, -11800), (6400, 0), (6400, 11800)], width=850, kind="asphalt", markings=True, name="EastAvenue")
    a.road([(-11800, -5800), (0, -5800), (11800, -5800)], width=850, kind="asphalt", markings=True, name="SouthCross")
    a.road([(-11800, 5800), (0, 5800), (11800, 5800)], width=850, kind="asphalt", markings=True, name="NorthCross")

    a.style("glass", "M_BuildingConcrete", (0.03, 0.04, 0.08), 1.0)
    a.style("brick", "M_BuildingBrick", (0.10, 0.03, 0.04), 0.8)
    a.style("slate", "M_BuildingConcrete", (0.10, 0.09, 0.14), 0.7)

    # Downtown skyscraper clusters organized inside city blocks between avenues.
    a.cluster(3200, -3200, "glass", [(0, 0, 3, 3, 11), (0, -2400, 2, 2, 7, {"style": "slate"})], yaw=0, mirror=True, gap=260)
    a.cluster(-3200, -3200, "slate", [(0, 0, 2, 3, 9), (0, -2400, 2, 2, 5, {"style": "brick"})], yaw=0, mirror=True, gap=260)
    a.cluster(9200, -2800, "glass", [(0, 0, 2, 3, 10), (0, -2800, 2, 2, 6, {"style": "brick"})], yaw=0, mirror=True, gap=260)
    a.cluster(-9200, -2800, "brick", [(0, 0, 2, 2, 8), (0, -2800, 2, 2, 11, {"style": "glass"})], yaw=0, mirror=True, gap=260)
    a.cluster(3200, -8800, "slate", [(0, 0, 2, 2, 6), (2200, 0, 2, 2, 8, {"style": "glass"})], yaw=0, mirror=True, gap=260)
    a.cluster(-3200, -8800, "brick", [(0, 0, 2, 2, 5), (-2200, 0, 2, 2, 9, {"style": "slate"})], yaw=0, mirror=True, gap=260)
    a.cluster(9200, -8800, "glass", [(0, 0, 2, 2, 10)], yaw=0, mirror=True, gap=260)
    a.cluster(-9200, -8800, "slate", [(0, 0, 2, 2, 7)], yaw=0, mirror=True, gap=260)

    # Parked vehicles along downtown avenues.
    a.prop_line("VH_CompactSedan_Factory_Static", (-5200, -11000), (-3200, -11000), 3, 360, yaw=0, mirror=True)
    a.prop_line("VH_CityBus_Factory_Static", (4200, -11000), (6200, -11000), 2, 480, yaw=0, mirror=True)

    # Neon sign lights pulsing magenta & cyan down the avenues.
    a.lights = [
        {"x": b["x"] + 0.65 * b["radius"], "y": b["y"], "z": 700 + 250 * (i % 4), "color": ((1.0, 0.05, 0.7), (0.05, 0.85, 1.0))[i % 2]}
        for i, b in enumerate(a.buildings[::2])
    ]
    return a


def cliffside_temple():
    a = Arena(
        "CliffsideTemple", "CLIFFSIDE TEMPLE", "Storm-Battered Terraces",
        "Ancient stone sanctuaries climbing terraced cliffs above a storm-lit abyss, linked by processional causeways, pine groves, and mossy outcrops.",
        "Ruins", 14000, 10500, ("ForestStones", "GraniteRock", "ForestMoss"),
        (-22, -80, 2.7, (0.7, 0.76, 0.9), 0.025, (0.16, 0.19, 0.25)),
    )
    a.terrace(0, 0, 10000, 27000, 1200, mirror=False)
    for x, width, top in ((7600, 5200, 1700), (11400, 2400, 2300)):
        a.terrace(x, 0, width, 27000, top, 1, mirror=False)
    # Terraces + storm-sheltered cliff caverns and overhanging stone ledges.
    a.terrace(-6500, 0, 3000, 27000, 1200, mirror=False)
    for s in a.spawns:
        s["z"] = 1200
    a.cave([(9400, -5800, 1650), (11200, -2400, 1720), (9400, 1000, 1650)], radius=640, surface=1, name="UpperSanctumCavern")
    a.overhang(10200, 5600, 2650, radius=1750, thickness=460, surface=1, mirror=False, name="StormShelfOverhang")

    # Stone processional ways ascending the sanctuary terraces.
    a.road([(0, -10800), (0, 0), (0, 10800)], width=950, kind="cobble", markings=False, name="SanctuaryProcession")
    a.road([(-4800, -8600), (-4800, 0), (-4800, 8600)], width=700, kind="cobble", markings=False, name="CliffEdgePath")
    a.road([(7400, -8600), (7400, 0), (7400, 8600)], width=700, kind="cobble", markings=False, name="UpperTerraceWalk")

    a.style("temple", "M_BuildingConcrete", (0.35, 0.33, 0.28), 0.65)
    a.style("sanctum", "M_BuildingConcrete", (0.28, 0.27, 0.24), 0.55)

    # Sanctuary halls & terraced shrines.
    a.cluster(3200, -4400, "temple", [(0, 0, 3, 2, 3), (-1800, -1800, 2, 2, 2, {"ruin": 0.35, "lost": 0.2})], yaw=0, mirror=True)
    a.cluster(7600, -4200, "sanctum", [(0, 0, 2, 2, 4), (0, -3600, 2, 2, 3, {"style": "temple"})], yaw=0, mirror=True)

    # Iconic ring of tall stone columns framing the central court.
    for i in range(8):
        turn = math.tau * (i + 0.5) / 16
        a.put_building(3800 * math.cos(-turn), 3800 * math.sin(-turn), 1, 1, 2 + i % 3, "temple")

    # Ruined outbuildings along the western cliff drop.
    a.cluster(-6400, -5600, "temple", [
        (0, 0, 1, 2, 3, {"ruin": 0.4, "lost": 0.3}),
        (0, -2800, 2, 1, 2, {"ruin": 0.4, "lost": 0.25}),
    ], yaw=0, mirror=True)

    # Storm-battered pine/hemlock groves & mossy cliff outcrops.
    for fx, fy, rad, cnt in (
        (-7400, -10800, 1900, 12), (-7400, 10800, 1900, 12),
        (11400, -9600, 1600, 10), (11400, 9600, 1600, 10),
        (11400, 0, 1600, 9),
    ):
        a.foliage_cluster(fx, fy, rad, cnt, PINE_CORE, PINE_EDGE, size=(0.7, 1.25), ground_rocks=MOSSY_BOULDERS)
    for rx, ry, rad in ((-7800, -1800, 1600), (-7800, 2200, 1600), (10800, -4800, 1500), (10800, 4800, 1500)):
        a.rock_feature(rx, ry, rad, MOSSY_OUTCROPS, MOSSY_BOULDERS, CREEK_PEBBLES, count=14, size=(0.8, 1.75))
    return a


def park_arena():
    a = Arena(
        "ParkArena", "PARK ARENA", "City Park and Four Blocks",
        "A diggable central park crossed by a winding creek and destructible footbridges, ringed by wide city boulevards and four downtown skyscraper blocks.",
        "City", 17500, 10500, ("MeadowTurf", "ForestDirt", "ForestStones"),
        (-44, -125, 10.0, SUN, 0.004, (0.48, 0.62, 0.78)),
        fluid={"z": -10, "color": (0.02, 0.14, 0.18), "glow": None, "kind": "water"},
        level_path="/Game/ColossusRising/City/Maps/ParkArena",
    )
    # Winding creek/pond waterway slicing through the central park with natural rocky banks.
    a.waterway([(-7600, -3400), (-3600, -1800), (0, -600), (3800, -2000), (7600, -3200)],
               width=1300, depth=220, bed_surface=2, bank_rocks=MOSSY_OUTCROPS, bank_pebbles=RIVER_PEBBLES, bank_trees=RIPARIAN_TREES)

    # Organic park berms flanking the central lawn.
    a.ridge([(-6400, 5600), (-3200, 6800), (1400, 6200)], 2200, 520, surface=0)
    a.ridge([(2200, -7600), (5400, -6800), (7000, -4800)], 1900, 480, surface=0)

    # Wide city boulevard ring surrounding the park + central walkways crossing the creek via destructible bridges.
    a.road([(-9000, -13800), (9000, -13800), (9000, 13800), (-9000, 13800), (-9000, -13800)], width=1200, kind="asphalt", markings=True, bridge_over_water=False, name="ParkBoulevard")
    a.road([(0, -13800), (0, -600), (0, 13800)], width=850, kind="cobble", markings=False, bridge_style="stone_arch", name="CentralParkWalk")
    a.road([(-4200, -9000), (-4200, -2000), (-4200, 9000)], width=700, kind="cobble", markings=False, bridge_style="stone_arch", name="WestParkWalk")
    a.road([(4200, -9000), (4200, -2000), (4200, 9000)], width=700, kind="cobble", markings=False, bridge_style="stone_arch", name="EastParkWalk")

    a.style("limestone", "M_BuildingConcrete", (0.68, 0.61, 0.49), 0.90)
    a.style("red_brick", "M_BuildingBrick", (0.20, 0.050, 0.028), 0.85)
    a.style("glass", "M_BuildingConcrete", (0.09, 0.10, 0.11), 1.00)
    a.style("sandstone", "M_BuildingConcrete", (0.72, 0.45, 0.27), 0.92)
    a.style("grey", "M_BuildingConcrete", (0.34, 0.34, 0.33), 0.75)

    # Four downtown city blocks framing the east and west boulevards.
    a.cluster(12600, -6200, "glass", [(0, 0, 3, 4, 14), (0, 3400, 3, 3, 9, {"style": "red_brick"}), (0, -3400, 3, 3, 7, {"style": "limestone"})], yaw=0, mirror=False, gap=240)
    a.cluster(12600, 6200, "sandstone", [(0, 0, 3, 4, 12), (0, -3400, 3, 3, 8, {"style": "grey"}), (0, 3400, 3, 3, 15, {"style": "glass"})], yaw=0, mirror=False, gap=240)
    a.cluster(-12600, -6200, "limestone", [(0, 0, 3, 4, 11), (0, 3400, 3, 3, 16, {"style": "sandstone"}), (0, -3400, 3, 3, 6, {"style": "red_brick"})], yaw=0, mirror=False, gap=240)
    a.cluster(-12600, 6200, "grey", [(0, 0, 3, 4, 13), (0, -3400, 3, 3, 10, {"style": "glass"}), (0, 3400, 3, 3, 8, {"style": "red_brick"})], yaw=0, mirror=False, gap=240)

    # Parked city cars & buses along the north and south park boulevards.
    a.prop_line("VH_CompactSedan_Factory_Static", (-7200, -15200), (-3600, -15200), 3, 350, yaw=0, mirror=True)
    a.prop_line("VH_CityBus_Factory_Static", (3600, -15200), (6200, -15200), 2, 480, yaw=0, mirror=True)

    # Lush park canopy groves & mossy boulder outcrops.
    for fx, fy, rad, cnt in (
        (-5800, 5600, 2200, 18), (5800, 5600, 2200, 18),
        (-5800, -6600, 2100, 16), (5800, -6600, 2100, 16),
        (-2800, 9600, 1800, 12), (2800, 9600, 1800, 12),
    ):
        a.foliage_cluster(fx, fy, rad, cnt, OAK_CORE, OAK_EDGE, size=(0.75, 1.25), ground_rocks=MOSSY_BOULDERS)
    for rx, ry, rad in ((-6400, 2200, 1300), (6400, 2200, 1300), (-2600, -5600, 1200), (2600, -5600, 1200)):
        a.rock_feature(rx, ry, rad, MOSSY_OUTCROPS, MOSSY_BOULDERS, RIVER_PEBBLES, count=10, size=(0.7, 1.4))
    return a


ARENAS = (volcanic_forge, desert_canyon, island_cove, aegean_town, oil_rig, rocket_launch_complex, frozen_harbour, neon_rooftops, cliffside_temple, park_arena)


# Buildings to add along the streets: how many at most, storeys, styles, chance of a tower. Then who drives there.
CITY_BLOCKS = {
    "VolcanicForge": (26, (2, 5), ("basalt", "iron", "slag"), 0.05, "Industrial"),
    "DesertCanyon": (18, (1, 3), None, 0.0, "Rural"),
    "IslandCove": (26, (2, 5), None, 0.05, "Residential"),
    "AegeanTown": (44, (1, 3), ("white", "white", "white", "blue"), 0.0, "Residential"),
    "OilRig": (12, (1, 3), ("deck", "steel"), 0.0, "Industrial"),
    "RocketLaunch": (24, (2, 4), ("assembly",), 0.05, "Industrial"),
    "FrozenHarbour": (30, (2, 5), None, 0.05, "Industrial"),
    "NeonRooftops": (48, (4, 11), ("glass", "brick", "slate"), 0.15, "Downtown"),
    "CliffsideTemple": (18, (2, 3), ("temple", "sanctum"), 0.0, "Residential"),
    "ParkArena": (52, (4, 11), ("limestone", "red_brick", "glass", "sandstone", "grey"), 0.15, "Downtown"),
}


def plan(map_id=None):
    all_of_them = [make() for make in ARENAS]
    out = [a for a in all_of_them if map_id in (None, a.id)]
    for a in out:
        count, storeys, styles, tower, a.district = CITY_BLOCKS[a.id]
        a.added = a.densify(count, storeys, styles or tuple(a.styles), tower)
    return out


# -- Rich SVG top-down blueprint renderer ----------------------------------------------------------------------------

ROAD_COLORS = {
    "asphalt": "#3a3d42",
    "concrete": "#8e8d87",
    "cobble": "#a89c86",
    "dirt": "#9c7e5b",
    "industrial": "#4c4844",
    "steel": "#535d66",
}


def draw(arena, folder):
    """A layered top-down architectural blueprint, north up."""
    h = arena.half
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%d %d %d %d" width="900" height="900">' % (-h, -h, 2 * h, 2 * h),
        '<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (-h, -h, 2 * h, 2 * h, _bg_color(arena)),
    ]

    def rect(x, y, w, d, fill, yaw=0, stroke="", sw=0, note=""):
        s_attr = ' stroke="%s" stroke-width="%d"' % (stroke, sw) if stroke else ""
        out.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s"%s transform="rotate(%d %d %d)">%s</rect>'
                   % (x - w / 2, -y - d / 2, w, d, fill, s_attr, -yaw, x, -y, "<title>%s</title>" % note if note else ""))

    # 1. Flat land tiers
    for t in sorted(arena.land, key=lambda t: t["top"]):
        shade = min(232, 152 + t["top"] // 22)
        rect(t["x"], t["y"], t["w"], t["d"], "rgb(%d,%d,%d)" % (shade, shade - 14, shade - 42),
             stroke="#5f5848", sw=40, note="%d m up" % (t["top"] / 100))

    # 2. Natural ridges / mounds
    for m in arena.mounds:
        out.append('<circle cx="%d" cy="%d" r="%d" fill="#6f624c" opacity="0.45"/>' % (m["x"], -m["y"], m["r"]))

    # 3. Carved waterways (rivers, channels, arroyos, lava fissures)
    for w in arena.waterways:
        pts_str = " ".join("%d,%d" % (px, -py) for px, py in w["points"])
        wcol = "#d84c18" if arena.fluid and arena.fluid.get("glow") else "#2b6f8a" if arena.fluid else "#7f6c50"
        out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%d" stroke-linecap="round" stroke-linejoin="round" opacity="0.88"/>' % (pts_str, wcol, w["width"]))
        out.append('<polyline points="%s" fill="none" stroke="#ffffff" stroke-width="%d" stroke-dasharray="300,500" opacity="0.18"/>' % (pts_str, max(40, w["width"] // 10)))

    # 3b. 3D Voxel caves (dashed underground tunnels) & overhangs (elevated shelves)
    for cv in arena.caves:
        pts_str = " ".join("%d,%d" % (px, -py) for px, py, _ in cv["points"])
        out.append('<polyline points="%s" fill="none" stroke="#1c1917" stroke-width="%d" stroke-linecap="round" stroke-dasharray="320,240" opacity="0.72"/>' % (pts_str, cv["radius"] * 1.6))
    for oh in arena.overhangs:
        out.append('<circle cx="%d" cy="%d" r="%d" fill="#8b7d6b" stroke="#2f2822" stroke-width="45" stroke-dasharray="220,140" opacity="0.48"/>' % (oh["x"], -oh["y"], oh["r"]))

    # 4. Roads & bridges
    for r in arena.roads:
        pts_str = " ".join("%d,%d" % (px, -py) for px, py in r["points"])
        rcol = ROAD_COLORS.get(r["kind"], "#4a4d52")
        if r["curbs"]:
            out.append('<polyline points="%s" fill="none" stroke="#232528" stroke-width="%d" stroke-linecap="round" stroke-linejoin="round"/>' % (pts_str, r["width"] + 120))
        out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%d" stroke-linecap="round" stroke-linejoin="round"/>' % (pts_str, rcol, r["width"]))
        if r["markings"]:
            out.append('<polyline points="%s" fill="none" stroke="#f0d97a" stroke-width="%d" stroke-dasharray="350,350" opacity="0.72"/>' % (pts_str, max(35, r["width"] // 22)))

    # 4b. Destructible procedural bridges (girder decks + load-bearing piers)
    for br in arena.bridges:
        bcol = "#c98b32" if br["style"] == "steel_truss" else "#b5aa94" if br["style"] == "stone_arch" else "#9ba2a8"
        rect(br["x"], br["y"], br["length"], br["width"], bcol, br["yaw"], stroke="#1b1c1f", sw=55, note="%s (%d spans, %d piers)" % (br["name"], len(br["spans"]), len(br["piers"])))
        # Subtle girder cross-lines along the span
        for sp in br["spans"]:
            rect(sp["x"], sp["y"], sp["length"] - 80, sp["width"] - 140, "none", sp["yaw"], stroke="#2d2f34", sw=30)
        for p in br["piers"]:
            out.append('<circle cx="%d" cy="%d" r="%d" fill="#2c2e33" stroke="#f4d35e" stroke-width="35"/>' % (p["x"], -p["y"], max(140, p["radius"])))

    # 5. Rock features (under foliage)
    for group in arena.scatter:
        if group.get("kind") == "rock":
            for place in group["places"]:
                x, y, _, _, sc = place[:5]
                out.append('<circle cx="%d" cy="%d" r="%d" fill="#6b6761" stroke="#3d3a36" stroke-width="25" opacity="0.88"/>' % (x, -y, max(90, int(140 * sc))))

    # 6. Building clusters (darker = taller)
    for b in arena.buildings:
        tone = max(28, 210 - 11 * b["storeys"])
        rect(b["x"], b["y"], b["bays"] * BAY, b["deep"] * BAY,
             "rgb(%d,%d,%d)" % (tone, tone, tone + 22), b["yaw"],
             stroke="#1d1e22", sw=45, note="%s, %d storeys" % (b["style"], b["storeys"]))

    # 7. Contextual props
    for p in arena.props:
        rect(p["x"], p["y"], p["radius"] * 1.4, p["radius"] * 1.4, "#c85e2a", p["yaw"], stroke="#3a1c0c", sw=35, note=p["piece"])

    # 8. Foliage canopy groves (semi-transparent overlapping circles)
    for group in arena.scatter:
        if group.get("kind", "foliage") == "foliage":
            for place in group["places"]:
                x, y, _, _, sc = place[:5]
                out.append('<circle cx="%d" cy="%d" r="%d" fill="#3f6b36" opacity="0.62"/>' % (x, -y, max(120, int(230 * sc))))

    # 9. Central objective zone & player spawns
    out.append('<circle cx="0" cy="0" r="%d" fill="none" stroke="#ffd166" stroke-width="65" stroke-dasharray="260,220" opacity="0.85"/>' % MIDDLE_CLEAR)
    for s in arena.spawns:
        out.append('<circle cx="%d" cy="%d" r="650" fill="#1fd655" stroke="#0c1b10" stroke-width="95"/>' % (s["x"], -s["y"]))

    # 10. Title banner
    out.append('<rect x="%d" y="%d" width="%d" height="1500" fill="#000000" opacity="0.45"/>' % (-h + 300, -h + 300, 12800))
    out.append('<text x="%d" y="%d" font-size="880" font-family="sans-serif" fill="#ffffff" font-weight="bold">%s</text></svg>' % (-h + 550, -h + 1320, arena.entry["name"]))
    with open(os.path.join(folder, arena.id + ".svg"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(out))


def _bg_color(arena):
    if arena.fluid:
        if arena.fluid.get("glow"):
            return "#5e1c0a"
        c = arena.fluid["color"]
        return "rgb(%d,%d,%d)" % tuple(min(255, int(255 * v ** 0.45)) for v in c)
    return "#b8ab8c"


def main():
    arenas = plan()
    if "--ini" in sys.argv:
        print("\n".join(a.ini_line() for a in arenas))
        return 0
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Saved", "ArenaPlans")
    os.makedirs(folder, exist_ok=True)
    failed = 0
    for a in arenas:
        problems = a.problems()
        failed += bool(problems)
        n_scatter = sum(len(g["places"]) for g in a.scatter)
        print("%-16s %-6s %2d bldgs %2d props %2d roads %2d brdg %d water %3d scatter  %s" % (
            a.id, a.size(), len(a.buildings), len(a.props), len(a.roads), len(a.bridges), len(a.waterways), n_scatter,
            "; ".join(problems) or "OK",
        ))
        draw(a, folder)
    print("Drawings in " + os.path.normpath(folder))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
