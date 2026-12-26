"""Procedural layouts for the arenas of MapCatalog.md that have no level yet. Plain Python, no Unreal:

    python dev-tools/Python/arena_rules.py                 check every layout and draw it to Saved/ArenaPlans
    python dev-tools/Python/arena_rules.py --ini           print the catalog lines for Config/DefaultGame.ini

build_arena_maps.py turns a layout into a level. Lengths are in cm, the two sides start south and north, and everything
placed on one side is placed again half a turn around the middle, so that neither side has the better half.

The rules every layout must pass (MapCatalog.md, "What every arena must offer", and what the modes look for):
  starts 190 to 240 m apart; four or more roofs of 12 x 12 m within 200 m of the middle; open ground around the middle
  for five locations; enough to destroy; diggable ground; nothing overlapping, outside the walls or on a start.
"""

import math
import os
import random
import sys
import zlib

BAY = 600                 # one bay of a generated building
STOREY = 380              # roughly, for the drawings only
SPAWN_CLEAR = 1900
MIDDLE_CLEAR = 1400       # the first location and the first fight
MIN_DESTRUCTIBLE = 20
DLC = ("FrozenHarbour", "NeonRooftops", "CliffsideTemple")


def both(item):
    """The item and the same one half a turn around the middle."""
    other = dict(item, x=-item["x"], y=-item["y"])
    if "yaw" in other:
        other["yaw"] = (other["yaw"] + 180) % 360
    return [item, other]


class Arena:
    """Collects a layout. Land is raised ground (voxel boxes) above a floor at height 0; fluid is drawn only."""

    def __init__(self, map_id, name, archetype, blurb, theme, half, spawn_y, ground, sky, fluid=None, spawn_z=0):
        self.id, self.half = map_id, half
        self.rng = random.Random(zlib.crc32(map_id.encode()))
        self.entry = {"name": name, "archetype": archetype, "blurb": blurb, "theme": theme}
        self.ground, self.sky, self.fluid = ground, sky, fluid
        self.land, self.mounds, self.buildings, self.props, self.scatter = [], [], [], [], []
        self.spawns = [{"x": 0, "y": -spawn_y, "z": spawn_z, "yaw": 90}, {"x": 0, "y": spawn_y, "z": spawn_z, "yaw": -90}]
        self.styles = {}
        self.lights = []

    # -- ground

    def terrace(self, x, y, width, depth, top, surface=0, mirror=True):
        """Raised land with a flat top. Later ones are higher up and may stand on earlier ones."""
        item = {"x": x, "y": y, "w": width, "d": depth, "top": top, "surface": surface}
        self.land += both(item) if mirror and (x, y) != (0, 0) else [item]

    def mound(self, x, y, radius, height, surface=1, hole=False):
        """A rounded hill, or with hole a hollow of that depth."""
        self.mounds += both({"x": x, "y": y, "r": radius, "height": height, "surface": surface, "hole": hole})

    def height_at(self, x, y):
        return max([t["top"] for t in self.land if abs(x - t["x"]) <= t["w"] / 2 and abs(y - t["y"]) <= t["d"] / 2] or [0])

    # -- things that stand

    def style(self, name, parent, tint, window=0.6):
        self.styles[name] = {"parent": parent, "tint": tint, "window": window}

    def fits(self, x, y, radius, gap=350):
        """Room for something of this radius: inside the walls, clear of the starts, the middle and the way between."""
        if max(abs(x), abs(y)) + radius > self.half - 300:
            return False
        if math.hypot(x, y) < MIDDLE_CLEAR + radius or (abs(x) < 600 + radius and abs(y) < abs(self.spawns[0]["y"])):
            return False
        if any(math.dist((x, y), (s["x"], s["y"])) < SPAWN_CLEAR + radius for s in self.spawns):
            return False
        if math.hypot(2 * x, 2 * y) < 2 * radius + gap:     # would meet its own twin
            return False
        return all(math.dist((x, y), (o["x"], o["y"])) >= radius + o["radius"] + gap for o in self.buildings + self.props)

    def put_building(self, x, y, bays, deep, storeys, style, yaw=0, footprint=0, ruin=0.0, lost=0.0, check=True, gap=350):
        radius = 0.5 * BAY * math.hypot(bays, deep)
        if check and not self.fits(x, y, radius, gap):
            return False
        # A building must not hang over the edge of the land it stands on.
        corners = [self.height_at(x + i * radius * 0.6, y + j * radius * 0.6) for i in (-1, 1) for j in (-1, 1)]
        if check and len(set(corners + [self.height_at(x, y)])) > 1:
            return False
        self.buildings += both({"x": round(x), "y": round(y), "z": self.height_at(x, y), "yaw": yaw, "bays": bays, "deep": deep, "storeys": storeys,
                                "style": style, "footprint": footprint, "ruin": ruin, "lost": lost, "radius": radius})
        return True

    def put_prop(self, piece, x, y, radius, yaw=0, z=None, check=True):
        if check and not self.fits(x, y, radius, 200):
            return False
        self.props += both({"piece": piece, "x": round(x), "y": round(y), "z": self.height_at(x, y) if z is None else z, "yaw": yaw, "radius": radius})
        return True

    def sprinkle(self, count, area, place, what):
        """Tries random spots in area (x0, x1, y0, y1) until count of them have taken."""
        done = 0
        for _ in range(count * 200):
            if done == count:
                break
            x, y = self.rng.uniform(area[0], area[1]), self.rng.uniform(area[2], area[3])
            done += place(x, y)
        if done < count:
            raise ValueError("%s: only %d of %d %s fit" % (self.id, done, count, what))

    def towers(self, spots, bays, deep, storeys, style, **more):
        """Landmarks at spots chosen by hand, the rest of the rules still holding."""
        for x, y in spots:
            if not self.put_building(x, y, bays, deep, storeys, style, **more):
                raise ValueError("%s: no room for a %dx%d tower at %d, %d" % (self.id, bays, deep, x, y))

    def blocks(self, count, area, style, bays=(2, 3), deep=(2, 3), storeys=(2, 6), **more):
        def place(x, y):
            return self.put_building(x, y, self.rng.randint(*bays), self.rng.randint(*deep), self.rng.randint(*storeys), style,
                                     yaw=self.rng.choice((0, 90)), **more)
        self.sprinkle(count, area, place, style + " buildings")

    def litter(self, count, area, pieces, radius):
        def place(x, y):
            return self.put_prop(self.rng.choice(pieces), x, y, radius, self.rng.choice((0, 90, 180, 270)))
        self.sprinkle(count, area, place, "props")

    def decorate(self, meshes, count, area, size=(0.8, 1.2), sink=15, clear=900):
        """Trees and rocks without collision, out of the way of everything."""
        places = []
        for _ in range(count * 30):
            if len(places) >= count:
                break
            x, y = self.rng.uniform(area[0], area[1]), self.rng.uniform(area[2], area[3])
            if math.hypot(x, y) < 3000 or any(math.dist((x, y), (o["x"], o["y"])) < o["radius"] + 250 for o in self.buildings + self.props) \
                    or any(math.dist((x, y), (s["x"], s["y"])) < SPAWN_CLEAR for s in self.spawns) \
                    or any(math.dist((x, y), (p[0], p[1])) < clear for p in places):
                continue
            places.append((round(x), round(y), self.height_at(x, y) - sink, round(self.rng.uniform(0, 360)), round(self.rng.uniform(*size), 2)))
        self.scatter += [{"mesh": mesh, "places": places[i::len(meshes)]} for i, mesh in enumerate(meshes) if places[i::len(meshes)]]

    # -- the rules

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
                # Circles around boxes, so a little contact between them is not a collision.
                if math.dist((a["x"], a["y"]), (b["x"], b["y"])) < 0.7 * (a["radius"] + b["radius"]):
                    out.append("overlap at %d, %d" % (a["x"], a["y"]))
        for s in self.spawns:
            if s["z"] != self.height_at(s["x"], s["y"]):
                out.append("start at the wrong height")
        return out

    def size(self):
        side = 2 * self.half
        return "Small" if side <= 25000 else "Medium" if side <= 50000 else "Large"

    def level(self):
        return "/Game/ColossusRising/%s/Maps/%s" % (self.id, self.id)

    def ini_line(self):
        e, metres = self.entry, 2 * self.half // 100
        return ('+Maps=(MapId="%s",DisplayName="%s",Archetype="%s",Blurb="%s",SizeLabel="%d m x %d m",Size=%s,Theme=%s,Level="%s.%s",Preview="/Game/ColossusRising/UI/Maps/T_Map_%s.T_Map_%s"%s)'
                % (self.id, e["name"], e["archetype"], e["blurb"], metres, metres, self.size(), e["theme"], self.level(), self.id,
                   self.id, self.id, ",bDLC=True" if self.id in DLC else ""))


# -- The nine arenas ------------------------------------------------------------------------------------------------------
# A sky is (sun pitch, sun yaw, sun lux, sun colour, fog density, fog colour). Surfaces are names of VST_Env_ assets.

SUN = (1.0, 0.96, 0.9)
FOREST = "/Game/MWBroadleafForest/Meshes/"
ROCKS = [FOREST + "Rocks/SM_BF_RockLarge_" + c for c in "AB"] + [FOREST + "Rocks/SM_BF_Rock_" + c for c in "AB"]
TREES = [FOREST + "Trees/Oak/SM_BF_TreeOakMedium_" + c for c in "ABC"]
CARS = ["VH_CompactSedan_Factory_Static", "VH_Minivan_Factory_Static", "VH_DeliveryTruck_Factory_Static", "VH_CityBus_Factory_Static"]
BOXES = ["PK_Container_20ft_Standard_%s_Closed" % c for c in ("Blue", "Gray", "Green", "Orange")]


def volcanic_forge():
    a = Arena("VolcanicForge", "VOLCANIC FORGE", "Forge Over Lava Channels", "Forge towers on islands of black rock, cut apart by channels of lava. "
              "Bring a tower down to cross.", "Industrial", 14000, 10500, ("GraniteRock", "WastelandRoughSoil", "WastelandClay"),
              (-18, -60, 3.0, (1.0, 0.55, 0.35), 0.02, (0.22, 0.09, 0.05)), fluid={"z": 120, "color": (0.05, 0.008, 0.0), "glow": (1.1, 0.16, 0.008)}, spawn_z=350)
    # Islands with 9 m channels between them; the middle one carries the first fight.
    a.terrace(0, 0, 9000, 6000, 350)
    a.terrace(0, -9200, 11000, 10600, 350)
    a.terrace(9400, 0, 8000, 6000, 350)
    a.terrace(9800, -9200, 6800, 8400, 350)
    a.terrace(-9800, -9200, 6800, 8400, 350)
    a.style("basalt", "M_BuildingConcrete", (0.06, 0.05, 0.05), 0.3)
    a.style("iron", "M_BuildingMetal", (0.16, 0.08, 0.05), 0.5)
    a.towers([(3000, -6500), (-3000, -6500)], 2, 2, 7, "iron")
    a.towers([(8600, 0)], 3, 3, 9, "basalt")
    a.towers([(9800, -8500), (-9800, -8500)], 2, 2, 11, "iron")
    a.blocks(6, (-5000, 5000, -12800, -5500), "basalt", storeys=(2, 4))
    a.mound(12800, 8000, 2600, 2200)
    a.decorate(ROCKS, 60, (-13500, 13500, -13500, 13500), (0.7, 1.8))
    return a


def desert_canyon():
    a = Arena("DesertCanyon", "DESERT CANYON", "Sandstone Canyon", "A wide canyon floor under high ledges, with spires that fall across the way "
              "and a crashed airliner in the sand.", "Ruins", 15000, 11000, ("WastelandSand", "Sandstone", "SandstoneGravel"),
              (-42, -30, 9.0, (1.0, 0.86, 0.66), 0.012, (0.55, 0.38, 0.22)))
    # The canyon walls, in two steps.
    a.terrace(12400, 0, 5200, 30000, 1400, 1)
    a.terrace(13600, 0, 2800, 30000, 2800, 1)
    a.style("sandstone", "M_BuildingConcrete", (0.55, 0.30, 0.16), 0.0)
    a.towers([(5200, -3800), (-5200, -7800)], 2, 2, 8, "sandstone")
    a.towers([(3200, -8200), (-7600, -2600), (8200, -9600)], 1, 1, 9, "sandstone")
    a.put_prop("AK_Airliner_NarrowBody", -4200, -12300, 2000, 20)
    a.blocks(5, (-9000, 9000, -13500, -2000), "sandstone", bays=(1, 2), deep=(1, 2), storeys=(3, 7))
    for x, y in ((8000, -3000), (-8500, 3500), (2500, -5000)):
        a.mound(x, y, 1500, 450, 0)
    a.decorate(ROCKS, 90, (-9500, 9500, -14500, 14500), (0.8, 2.4))
    return a


def island_cove():
    a = Arena("IslandCove", "ISLAND COVE", "Ruins, Wrecks and a Beach City", "A shallow bay with old stone ruins on one side, hotels on the other "
              "and wrecks sticking out of the water.", "Ruins", 17500, 10800, ("WastelandSand", "ForestMoss", "ForestStones"),
              (-52, -140, 10.0, SUN, 0.004, (0.45, 0.62, 0.75)), fluid={"z": 110, "color": (0.01, 0.16, 0.17), "glow": None}, spawn_z=300)
    # Beaches north and south for the starts, the city shore east and the headland west. The same after half a turn is not
    # possible with a city on one side and ruins on the other, so the two sides are built unmirrored there.
    a.terrace(0, -12800, 24000, 8000, 300)
    a.terrace(11800, 0, 9000, 17600, 300, mirror=False)
    a.terrace(-11800, 0, 9000, 17600, 600, 2, mirror=False)
    a.style("hotel", "M_BuildingConcrete", (0.85, 0.78, 0.66), 0.85)
    a.style("old_stone", "M_BuildingConcrete", (0.30, 0.30, 0.24), 0.6)
    a.style("rust", "M_BuildingMetal", (0.20, 0.07, 0.03), 0.1)
    # Half a turn carries the city onto the headland, so each entry below leaves one hotel and one ruin: swapped after.
    a.towers([(9400, -4200), (9400, 1800)], 2, 3, 10, "hotel")
    a.blocks(5, (8200, 15800, -7800, 7800), "hotel", storeys=(3, 8))
    for b in a.buildings:
        if b["x"] < 0:
            b.update(style="old_stone", z=600, ruin=0.45, lost=0.25, storeys=max(3, b["storeys"] // 2))
    a.towers([(2800, -5200)], 6, 1, 2, "rust")
    a.towers([(-4400, -2400)], 2, 2, 3, "rust")
    a.litter(3, (-6000, 6000, -8000, -2000), ["PK_Bulk_AggregatePile_Small"], 700)
    a.mound(15500, 13500, 4200, 2400, 1)
    a.decorate(TREES, 110, (-17000, 17000, -16500, 16500), (0.7, 1.1))
    return a


def aegean_town():
    a = Arena("AegeanTown", "AEGEAN TOWN", "White Town on a Hill", "White houses and blue domes stepping up from a harbour to a marble temple. "
              "Roofs make a stairway.", "City", 13500, 10500, ("SandstoneGround", "SandstoneGravel", "Sandstone"),
              (-48, -110, 10.0, SUN, 0.003, (0.42, 0.62, 0.85)), fluid={"z": 80, "color": (0.005, 0.07, 0.2), "glow": None})
    # The harbour square is dry land with the water along its south side. The hill rises to the east and west of it.
    a.terrace(0, 850, 27000, 25300, 150, 0, mirror=False)
    for s in a.spawns:
        s["z"] = 150
    for x, width, top in ((6800, 4400, 300), (10000, 4000, 700), (12300, 2400, 1100)):
        a.terrace(x, 0, width, 17000, top, 0)
    a.style("white", "M_BuildingConcrete", (0.92, 0.90, 0.85), 0.55)
    a.style("blue", "M_BuildingConcrete", (0.05, 0.14, 0.45), 0.2)
    a.style("marble", "M_BuildingConcrete", (0.80, 0.76, 0.68), 0.7)
    a.towers([(10000, -5200)], 4, 3, 3, "marble")        # temple and, mirrored, the domed church
    a.towers([(3400, -5600)], 3, 2, 3, "white")          # harbour warehouses
    a.towers([(12200, 1500), (6800, -7000)], 1, 1, 8, "blue")   # bell towers
    a.blocks(16, (4200, 13000, -8200, 8200), "white", bays=(1, 2), deep=(1, 2), storeys=(1, 3), gap=250)
    a.blocks(3, (-4200, 4200, -9000, -3000), "white", bays=(1, 2), deep=(1, 1), storeys=(1, 2))
    a.decorate(TREES, 50, (-13000, 13000, -13000, 13000), (0.4, 0.8))
    return a


def oil_rig():
    a = Arena("OilRig", "OIL RIG", "Platforms at Sea", "Decks on heavy legs over open water, with a derrick, tanks and containers. "
              "Throw them off the edge.", "Industrial", 12500, 10000, ("WastelandMud", "WastelandClay", "WastelandDirt"),
              (-30, -100, 5.0, (0.85, 0.9, 1.0), 0.012, (0.25, 0.32, 0.38)), fluid={"z": 450, "color": (0.006, 0.03, 0.045), "glow": None}, spawn_z=900)
    # Three decks above the water joined by bridges. Digging a deck away drops what stands on it.
    a.terrace(0, 0, 8000, 7000, 900)
    a.terrace(0, -8600, 9000, 6400, 900)
    a.terrace(0, -4500, 1800, 2200, 900, 1)
    a.terrace(8200, -8600, 4000, 4400, 900)
    a.terrace(5600, -8600, 1600, 1400, 900, 1)
    a.style("deck", "M_BuildingMetal", (0.55, 0.30, 0.02), 0.2)
    a.style("steel", "M_BuildingMetal", (0.14, 0.15, 0.16), 0.35)
    a.towers([(2900, -2000)], 2, 2, 4, "steel")
    a.towers([(3000, -7000), (-3000, -10200)], 2, 2, 3, "deck")
    a.towers([(8600, -8800)], 2, 2, 12, "steel")        # derrick
    a.litter(5, (-4300, 4300, -11500, -5800), BOXES, 350)
    a.litter(1, (6400, 10000, -10600, -6600), ["PK_Bulk_GrainSilo_10m"], 700)
    return a


def rocket_launch_complex():
    a = Arena("RocketLaunch", "ROCKET LAUNCH COMPLEX", "Twin Launch Pads", "Two rockets on their pads with service towers, an assembly building "
              "and fuel tanks along the crawler road.", "Industrial", 16000, 11000, ("WastelandDirt", "WastelandRoughSoil", "WastelandClay"),
              (-38, -75, 9.0, SUN, 0.006, (0.5, 0.55, 0.62)))
    a.terrace(9000, -5000, 5600, 5600, 250, 1)
    a.style("rocket", "M_BuildingMetal", (0.85, 0.85, 0.83), 0.0)
    a.style("gantry", "M_BuildingMetal", (0.45, 0.06, 0.02), 0.9)
    a.style("assembly", "M_BuildingConcrete", (0.55, 0.57, 0.58), 0.25)
    a.towers([(9000, -5000)], 1, 1, 16, "rocket")
    a.towers([(9000, -3200)], 1, 1, 17, "gantry")
    a.towers([(-8500, -8000)], 5, 4, 10, "assembly")
    a.towers([(4200, -8500)], 2, 2, 4, "assembly")
    a.litter(4, (-13000, 13000, -14000, -2500), ["PK_Bulk_GrainSilo_10m"], 700)
    a.litter(5, (-13000, 13000, -14000, -2500), ["PK_Bulk_PipeRack_12m"], 700)
    a.litter(4, (-7000, 7000, -10000, -2000), ["VH_DumpTruck_Factory_Static", "VH_TankerTruck_Factory_Static"], 500)
    return a


def frozen_harbour():
    a = Arena("FrozenHarbour", "FROZEN HARBOUR", "Ice and Wrecks", "Wrecked hulls locked in the ice between the quays. Warehouses, containers "
              "and grain silos to fight through.", "Industrial", 14500, 10800, ("WastelandMud", "GraniteRock", "WastelandClay"),
              (-14, -130, 3.5, (0.75, 0.83, 1.0), 0.02, (0.35, 0.42, 0.52)), fluid={"z": 60, "color": (0.45, 0.55, 0.62), "glow": None}, spawn_z=350)
    a.terrace(0, -11600, 26000, 5400, 350, 1)
    a.terrace(10800, 0, 6600, 17800, 350, 1)
    a.style("rust", "M_BuildingMetal", (0.20, 0.07, 0.03), 0.15)
    a.style("frost", "M_BuildingConcrete", (0.62, 0.68, 0.74), 0.5)
    a.towers([(9800, -5200), (9800, 2400)], 3, 3, 4, "frost")
    a.towers([(3200, -5400)], 6, 2, 2, "rust")           # hulls
    a.towers([(-4800, -2200)], 2, 2, 3, "rust")
    a.litter(2, (8800, 13000, -8000, 8000), ["PK_Bulk_GrainSilo_10m"], 700)
    a.litter(6, (-9000, 12500, -13500, -9500), BOXES, 350)
    a.decorate(ROCKS, 50, (-14000, 14000, -14000, 14000), (0.8, 1.6))
    return a


def neon_rooftops():
    a = Arena("NeonRooftops", "NEON ROOFTOPS", "Night City Towers", "Close-set towers at many heights under neon light. Climb, leap, and bring "
              "them down on each other.", "City", 13000, 10500, ("WastelandClay", "WastelandDirt", "WastelandRoughSoil"),
              (-35, -20, 0.6, (0.45, 0.55, 1.0), 0.018, (0.06, 0.02, 0.12)))
    a.style("glass", "M_BuildingConcrete", (0.03, 0.04, 0.07), 1.0)
    a.style("brick", "M_BuildingBrick", (0.09, 0.03, 0.04), 0.8)
    a.style("slate", "M_BuildingConcrete", (0.10, 0.09, 0.13), 0.7)
    a.towers([(2600, -3200), (-3000, -5400), (9500, -1500)], 3, 3, 10, "glass")
    # A grid with streets left open, at heights that differ from neighbour to neighbour.
    for gx in range(-4, 5):
        for gy in range(1, 5):
            a.put_building(gx * 2700 + a.rng.uniform(-150, 150), -gy * 2500 + a.rng.uniform(-150, 150), 2, 2, a.rng.randint(4, 12),
                           a.rng.choice(("glass", "brick", "slate")), gap=500) if a.rng.random() < 0.65 else None
    a.litter(5, (-11000, 11000, -12000, -1500), CARS, 500)
    # Signs, as light. Magenta and cyan in turn.
    a.lights = [{"x": b["x"] + 0.6 * b["radius"], "y": b["y"], "z": 700 + 250 * (i % 4), "color": ((1.0, 0.05, 0.7), (0.05, 0.8, 1.0))[i % 2]}
                for i, b in enumerate(a.buildings[::2])]
    return a


def cliffside_temple():
    a = Arena("CliffsideTemple", "CLIFFSIDE TEMPLE", "Storm-Battered Terraces", "Temple terraces stepping up a cliff above a long drop, with "
              "broken halls and columns in the storm.", "Ruins", 14000, 10500, ("ForestStones", "GraniteRock", "ForestMoss"),
              (-22, -80, 2.5, (0.7, 0.76, 0.9), 0.028, (0.16, 0.19, 0.25)))
    # Terraces step up to the east. The drop is to the west, where there is only the floor far below the raised court.
    a.terrace(0, 0, 10000, 27000, 1200, mirror=False)
    for x, width, top in ((7600, 5200, 1700), (11400, 2400, 2300)):
        a.terrace(x, 0, width, 27000, top, 1, mirror=False)
    a.terrace(-6500, 0, 3000, 27000, 1200, mirror=False)
    for s in a.spawns:
        s["z"] = 1200
    a.style("temple", "M_BuildingConcrete", (0.34, 0.32, 0.27), 0.65)
    a.towers([(3200, -4200), (-3400, -6800)], 3, 2, 3, "temple")
    a.towers([(7600, -3600), (7600, -8200)], 2, 2, 4, "temple")
    for i in range(8):                                   # a ring of columns around the court
        turn = math.tau * (i + 0.5) / 16
        a.put_building(3900 * math.cos(-turn), 3900 * math.sin(-turn), 1, 1, 2 + i % 3, "temple")
    a.blocks(4, (-7600, -1500, -12500, -2500), "temple", bays=(1, 2), deep=(1, 2), storeys=(2, 4), ruin=0.4, lost=0.3)
    a.decorate(ROCKS, 70, (-13500, 13500, -13500, 13500), (0.7, 1.6))
    return a


ARENAS = (volcanic_forge, desert_canyon, island_cove, aegean_town, oil_rig, rocket_launch_complex, frozen_harbour, neon_rooftops, cliffside_temple)


def plan(map_id=None):
    """Every layout, or the one of this id."""
    all_of_them = [make() for make in ARENAS]
    return [a for a in all_of_them if map_id in (None, a.id)]


def draw(arena, folder):
    """A drawing from above, north up. Darker buildings are taller."""
    h = arena.half
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="%d %d %d %d" width="800" height="800">' % (-h, -h, 2 * h, 2 * h)]

    def rect(x, y, w, d, fill, yaw=0, note=""):
        out.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s" transform="rotate(%d %d %d)">%s</rect>'
                   % (x - w / 2, -y - d / 2, w, d, fill, -yaw, x, -y, "<title>%s</title>" % note if note else ""))

    def paint(color):
        return "rgb(%d,%d,%d)" % tuple(min(255, int(255 * c ** 0.45)) for c in color)

    rect(0, 0, 2 * h, 2 * h, paint(arena.fluid["glow"] and (1.0, 0.2, 0.0) or arena.fluid["color"]) if arena.fluid else "#b8ab8c")
    for t in sorted(arena.land, key=lambda t: t["top"]):
        shade = min(230, 150 + t["top"] // 20)
        rect(t["x"], t["y"], t["w"], t["d"], "rgb(%d,%d,%d)" % (shade, shade - 18, shade - 50), note="%d m up" % (t["top"] / 100))
    for m in arena.mounds:
        out.append('<circle cx="%d" cy="%d" r="%d" fill="#7d6f55" opacity="0.6"/>' % (m["x"], -m["y"], m["r"]))
    for group in arena.scatter:
        for x, y, *_ in group["places"]:
            out.append('<circle cx="%d" cy="%d" r="110" fill="#5b6b3f"/>' % (x, -y))
    for b in arena.buildings:
        tone = max(30, 200 - 11 * b["storeys"])
        rect(b["x"], b["y"], b["bays"] * BAY, b["deep"] * BAY, "rgb(%d,%d,%d)" % (tone, tone, tone + 25), b["yaw"], "%s, %d storeys" % (b["style"], b["storeys"]))
    for p in arena.props:
        rect(p["x"], p["y"], p["radius"] * 1.4, p["radius"] * 1.4, "#c05a2b", p["yaw"], p["piece"])
    for s in arena.spawns:
        out.append('<circle cx="%d" cy="%d" r="600" fill="#19c94a" stroke="black" stroke-width="80"/>' % (s["x"], -s["y"]))
    out.append('<text x="%d" y="%d" font-size="900" font-family="sans-serif">%s</text></svg>' % (-h + 500, -h + 1200, arena.entry["name"]))
    with open(os.path.join(folder, arena.id + ".svg"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(out))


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
        print("%-16s %-6s %3d buildings %3d props  %s" % (a.id, a.size(), len(a.buildings), len(a.props), "; ".join(problems) or "OK"))
        draw(a, folder)
    print("Drawings in " + os.path.normpath(folder))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
