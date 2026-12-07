#!/usr/bin/env python3
"""Night Rooftops full level: world_local_night_rooftops.tscn ("Night Rooftops", in the Dev tab).

A 9-section cyber-noir skyscraper run tailored to the Shuriken Launcher and the Ninja Clan, winding
North -> East -> North -> West -> North across the midnight skyline to the Shuriken Master's Crown
and an Extraction Helipad:

1. South Tower & East Billboard Tower (Warm-Up):
   Two idle ninjas on Building 1 and an idle billboard ninja behind a ShotCover panel on the detached
   East Tower (only kunai scatters hurt it). Teaches the big star and slow-mo kunai scatter behind cover.
2. Corporate Helipad (Live Ninja Skirmish):
   Landing closes Bridge 1 and spawns four circling, star-dodging ninjas around the weathered helipad.
3. Twin-Billboard Overpass (Live Peekers & Double-Scatter Alley):
   North of Building 3 sits a detached terrace with two South-facing neon billboards and two live
   peekers, plus two ground ninjas. Firing a star up the centre alley lets one horizontal scatter hit both.
   Clearing opens Bridge 3 heading East.
4. The Hollow Atrium (Skyscraper Lightwell Courtyard):
   A 36 m x 36 m rooftop ring wrapped around a 12 m x 12 m open-air window-lined lightwell shaft.
   Six circling ninjas flank around the ring while your stars fly straight over the abyss.
5. Parallel Sky-Rails & East Sniper Tower (after Checkpoint 5):
   Two narrow 1-tile parallel steel catwalks run 30 m North over the midnight chasm with sinking
   single-player entry gates (so carriers must split one per bridge: Shooter on the Left, Front
   carrier on the Right, naturally aiming the Shuriken Launcher East). Four live billboard peekers
   hide behind ShotCover walls on a separate skyscraper on the right and fire across the gap.
6. Twin Skywalks & Central Sniper Spire:
   South and North towers joined by twin 6 m parallel skywalks flanking a detached central sniper spire
   over the midnight chasm. Five ninjas patrol the towers/skywalks while a peeker holds the centre spire.
   Clearing opens Bridge 6 heading West.
7. Crossfire Plaza (Endless Ninja Pressure + Twin West Peeker Spires):
   Two detached West billboard spires open fire while an endless survival wave of ninjas reinforces
   (max 3 alive) until both spire peekers are eliminated (StopSurvivalEvent + GroupsDefeatedGate).
8. The Broadcast Deck (Timed 45 s Survival Holdout):
   High-altitude comms deck with twin masts and skylights. Hold off 45 s of perimeter-spawning ninjas
   (max 6 alive) with piercing stars and 4-way kunai scatters.
9. The Shuriken Master's Crown (Climax Boss) + Extraction Helipad:
   Grand symmetrical spire housing the 30 HP Shuriken Master (two giant deflecting stars + swap teleports)
   and two elite flanking ninjas. Defeating them raises Bridge 9 to the glowing Extraction Helipad and
   EndLevelArea.

Run from the project root; see docs/level-creation-for-agents.md for bake / regenerate steps.
Bake with: BAKE_PLATFORMS_UNDER=Level/Bridges BAKE_PLATFORM_ITEM=0
"""
import sys

from levelgen import AREAS, BRIDGE_Y, CELL, EVENTS, FACE_SOUTH, GROUPS, Level, fmt, node_paths, rect, tf, world

OUT = "src/world/levels/world_local_night_rooftops.tscn"
FLOOR_TOP = -1.0

IDENTITY = "1, 0, 0, 0, 1, 0, 0, 0, 1"
ROT_P90 = "0, 0, 1, 0, 1, 0, -1, 0, 0"   # local -X -> +Z (South); local -Z -> -X (West)
ROT_M90 = "0, 0, -1, 0, 1, 0, 1, 0, 0"   # local -X -> -Z (North); local -Z -> +X (East)

# Cover panels have their neon face on local -X.
PANEL_FACE_WEST = IDENTITY
PANEL_FACE_EAST = FACE_SOUTH
PANEL_FACE_SOUTH = ROT_P90
PANEL_FACE_NORTH = ROT_M90

# Enemy facing (EnemyLocal faces -Z; prototype kept FACE_WEST = ROT_M90 for Building 1's peeker).
FACE_WEST_ENEMY = ROT_P90
FACE_EAST_ENEMY = ROT_M90
FACE_WEST_LEGACY = ROT_M90

# Carrier checkpoint markers (setter ahead, shooter behind).
NORTH_MARKERS = ((0, -0.5083), (0, 2.1002))
EAST_MARKERS = ((0.5083, 0), (-2.1002, 0))
WEST_MARKERS = ((-0.5083, 0), (2.1002, 0))
# Checkpoint 5 lines carriers up side-by-side facing East (Shooter on Left bridge, Front on Right bridge, 3.8 m apart).
PARALLEL_MARKERS = ((1.9, 0), (-1.9, 0))

# Narrow 1-tile parallel bridge geometry (Section 5: 2.2 m wide each, 1.6 m chasm between -> 3.8 m centre-to-centre).
# Positioned 6.58 m West of B5_EAST_BUILDING so a star fired through a gap hangs at x ~ 53.3, dead-level with peekers (53.58).
PARALLEL_WEST_X = 39.5
PARALLEL_EAST_X = 43.3
PARALLEL_MID_X = (PARALLEL_WEST_X + PARALLEL_EAST_X) * 0.5
PARALLEL_WIDTH = 2.2
PARALLEL_SCALE_X = PARALLEL_WIDTH / CELL
PARALLEL_WEST_BASIS = f"{PARALLEL_SCALE_X:.4f}, 0, 0, 0, 1, 0, 0, 0, 1"
PARALLEL_EAST_BASIS = f"{-PARALLEL_SCALE_X:.4f}, 0, 0, 0, 1, 0, 0, 0, -1"
PARALLEL_ENTRY_ROW = -32
PARALLEL_DECK_ROWS = tuple(range(-33, -42, -1))  # 9 permanent tiles = 26.99 m (z = -95.97 .. -122.96)
PARALLEL_EXIT_ROW = -42  # last tile before B5_EXIT_PAD: starts lowered, rises only once Building5 is cleared

CORNERS = ("SW", "SE", "NW", "NE")

# ---- Building footprints (grid cells; 1 cell = 2.999 m; forward = -z, east = +x). ----
# Section 1: South Tower + East Billboard Tower (exact prototype geometry preserved).
B1_MAIN = rect(-5, 4, -4, 3)
B1_WING = rect(-7, -6, -2, 2)
BUILDING_1 = B1_MAIN | B1_WING
EAST_TOWER = rect(7, 8, 1, 3)

# Section 2: Corporate Helipad (exact prototype geometry preserved).
B2_MAIN = rect(-6, 5, -17, -9)
B2_WING = rect(6, 7, -15, -11)
BUILDING_2 = B2_MAIN | B2_WING

# Section 3: Twin-Billboard Overpass + detached North Peeker Terrace (6 m North gap).
B3_MAIN = rect(-4, 3, -29, -22)
B3_NORTH_TERRACE = rect(-4, 3, -34, -32)

# Section 4: The Hollow Atrium (12x12 ring around a 4x4 open-air skyscraper lightwell).
B4_OUTER = rect(8, 19, -31, -20)
B4_PIT = rect(12, 15, -27, -24)
BUILDING_4 = B4_OUTER - B4_PIT

# Section 5: Parallel 1-Tile Sky-Rails -> North Exit Pad + detached East Sniper Building on the right.
B5_EXIT_PAD = rect(11, 15, -45, -43)        # 15 m x 9 m landing pad at north end of parallel bridges
B5_EAST_BUILDING = rect(17, 19, -42, -33)   # 9 m x 30 m separate sniper building on the right (~8.2 m chasm)

# Section 6: Twin Skywalks & Detached Central Sniper Spire.
B6_SOUTH = rect(10, 17, -54, -50)
B6_WEST_WALK = rect(10, 11, -58, -55)
B6_EAST_WALK = rect(16, 17, -58, -55)
B6_NORTH = rect(10, 17, -64, -59)
BUILDING_6 = B6_SOUTH | B6_WEST_WALK | B6_EAST_WALK | B6_NORTH
B6_CENTER_SPIRE = rect(13, 14, -57, -56)

# Section 7: Crossfire Plaza + Twin Detached West Peeker Spires (6 m West gap).
BUILDING_7 = rect(-3, 5, -66, -57)
B7_WEST_NORTH = rect(-7, -6, -65, -63)
B7_WEST_SOUTH = rect(-7, -6, -60, -58)

# Section 8: The Broadcast Deck (Timed 45 s Survival Holdout).
BUILDING_8 = rect(-6, 5, -80, -71)

# Section 9: The Shuriken Master's Crown (Grand Symmetrical Spire).
B9_MAIN = rect(-6, 5, -94, -85)
B9_WING_W = rect(-8, -7, -91, -88)
B9_WING_E = rect(6, 7, -91, -88)
BUILDING_9 = B9_MAIN | B9_WING_W | B9_WING_E

# Finale Walk-Off: Extraction Helipad.
B10_EXTRACTION = rect(-4, 3, -105, -99)

DISTINCT_ISLANDS = (
    BUILDING_1, EAST_TOWER, BUILDING_2, B3_MAIN, B3_NORTH_TERRACE,
    BUILDING_4, B5_EXIT_PAD, B5_EAST_BUILDING, BUILDING_6, B6_CENTER_SPIRE,
    BUILDING_7, B7_WEST_NORTH, B7_WEST_SOUTH, BUILDING_8, BUILDING_9, B10_EXTRACTION,
)
FLOOR = set().union(*DISTINCT_ISLANDS)


def _touches(a, b):
    return any((x + dx, z + dz) in b for x, z in a for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))


for _i, _a in enumerate(DISTINCT_ISLANDS):
    for _b in DISTINCT_ISLANDS[_i + 1:]:
        assert not (_a & _b) and not _touches(_a, _b), "Distinct rooftops/spires must not touch"

# ---- Nine 12 m x 6 m (4x2 cell) metallic truss skybridges. ----
# Each bridge spec: (number, orientation "NS"|"EW", cells, open_edges, framing_center_world).
def _ns_bridge(number, x_west, z_start, z_end):
    """North-South bridge from south row z_start northwards to z_end (inclusive, 4 rows)."""
    rows = tuple(range(z_start, z_end - 1, -1))
    assert len(rows) == 4
    cells = [(cx, cz) for cz in rows for cx in (x_west, x_west + 1)]
    open_edges = {
        (x_west, z_start + 1, "N"), (x_west + 1, z_start + 1, "N"),
        (x_west, z_end - 1, "S"), (x_west + 1, z_end - 1, "S"),
    }
    mid_x = (x_west + 1) * CELL
    mid_z = (z_start + z_end + 1) * 0.5 * CELL
    return (number, "NS", cells, open_edges, (mid_x, mid_z), (x_west, z_start, z_end))


def _ew_bridge(number, z_north, x_start, x_end):
    """East-West bridge from x_start to x_end (inclusive, 4 cols; direction sets animation stagger order)."""
    step = 1 if x_end > x_start else -1
    cols = tuple(range(x_start, x_end + step, step))
    assert len(cols) == 4
    cells = [(cx, cz) for cx in cols for cz in (z_north, z_north + 1)]
    x_min, x_max = min(x_start, x_end), max(x_start, x_end)
    open_edges = {
        (x_min - 1, z_north, "E"), (x_min - 1, z_north + 1, "E"),
        (x_max + 1, z_north, "W"), (x_max + 1, z_north + 1, "W"),
    }
    mid_x = (x_min + x_max + 1) * 0.5 * CELL
    mid_z = (z_north + 1) * CELL
    return (number, "EW", cells, open_edges, (mid_x, mid_z), (z_north, x_min, x_max))


BRIDGE_SPECS = (
    _ns_bridge(1, -1, -5, -8),     # B1 -> B2 (North)
    _ns_bridge(2, -1, -18, -21),   # B2 -> B3 (North)
    _ew_bridge(3, -26, 4, 7),      # B3 -> B4 (East)
    _ns_bridge(5, 13, -46, -49),   # B5 Exit Pad -> B6 (North)
    _ew_bridge(6, -62, 9, 6),      # B6 -> B7 (West)
    _ns_bridge(7, -1, -67, -70),   # B7 -> B8 (North)
    _ns_bridge(8, -1, -81, -84),   # B8 -> B9 (North)
    _ns_bridge(9, -1, -95, -98),   # B9 -> Extraction Helipad (North)
)

BRIDGES = {spec[0]: spec[2] for spec in BRIDGE_SPECS}
# Open parapet edges for standard bridges + both ends of Section 5's parallel 1-tile bridges.
PARALLEL_OPEN_EDGES = {
    (12, -31, "N"), (13, -31, "N"), (14, -31, "N"),
    (12, -43, "S"), (13, -43, "S"), (14, -43, "S"),
}
OPEN_PARAPET_EDGES = set().union(*(spec[3] for spec in BRIDGE_SPECS)) | PARALLEL_OPEN_EDGES
assert all(cell not in FLOOR for cells in BRIDGES.values() for cell in cells), "Bridge overlaps floor"

# ---- Spawn, Checkpoints, and Key World Positions ----
SPAWN_B1 = (-0.5, -1.0)  # world (0.0, -1.5)

# Building 1 prototype enemies & cover (preserved identically for verify_billboard_ninja.gd).
B1_NINJAS = (("Ninja1", -3, -4), ("Ninja2", 2, -4))
B1_COVER = (21.8, 7.5)
B1_PEEKER = (23.6, 7.5)

# Building 2 prototype enemies.
B2_NINJAS = (("Ninja3", -3, -13), ("Ninja4", 2, -13), ("Ninja5", -1, -16), ("Ninja6", 1, -16))

# Building 3: 2 ground ninjas + 2 live peekers behind South-facing billboards on North Terrace.
B3_NINJAS = (("B3Ninja1", -3, -26), ("B3Ninja2", 2, -26))
B3_PEEKERS = (
    ("B3PeekerW", -5.5, -95.6, FACE_SOUTH, "x"),
    ("B3PeekerE", 5.5, -95.6, FACE_SOUTH, "x"),
)

# Building 4: 6 circling ninjas ringing the Hollow Atrium lightwell.
B4_NINJAS = (
    ("B4NinjaNW", 11, -30), ("B4NinjaNE", 16, -30),
    ("B4NinjaEN", 18, -26), ("B4NinjaES", 18, -24),
    ("B4NinjaSW", 11, -21), ("B4NinjaSE", 16, -21),
)

# Building 5: Four live billboard peekers on the separate East Sniper Building (x = 53.58 behind walls at 51.78).
# Front carrier on the right bridge (x = 43.3) hangs the big star at x ~ 53.3, right beside each peeker for kunai scatter.
B5_PEEKER_ZS = (-99.0, -106.0, -113.0, -120.0)
B5_COVER_X = 51.78
B5_PEEKER_X = 53.58
B5_PEEKERS = tuple(
    (f"B5Peeker{idx}", B5_PEEKER_X, pz, FACE_WEST_LEGACY, "z")
    for idx, pz in enumerate(B5_PEEKER_ZS, 1)
)

# Building 6: Twin Skywalks (5 ninjas + 1 peeker on the detached Central Sniper Spire).
B6_NINJAS = (
    ("B6NinjaW", 10, -56), ("B6NinjaE", 17, -56),
    ("B6NinjaNW", 11, -61), ("B6NinjaNE", 16, -61), ("B6NinjaN", 13, -63),
)
B6_PEEKERS = (("B6SpirePeeker", 41.986, -167.944, FACE_SOUTH, "x"),)

# Building 7: Crossfire Plaza (2 live peekers on twin West Spires + endless ninja survival spawns).
B7_PEEKERS = (
    ("B7PeekerN", -17.6, -190.44, FACE_EAST_ENEMY, "z"),
    ("B7PeekerS", -17.6, -175.44, FACE_EAST_ENEMY, "z"),
)
B7_ENDLESS_SPAWNS = ((-1, -58), (4, -58), (4, -65), (-1, -65))

# Building 8: Broadcast Deck 45 s Survival Holdout.
B8_HOLDOUT_DURATION = 45.0
B8_HOLDOUT_SPAWNS = ((-5, -72), (4, -72), (-5, -76), (4, -76), (-4, -79), (3, -79))

# Building 9: Shuriken Master's Crown (Boss + 2 honor-guard ninjas, within 13 m launch range of landing).
BOSS_POS = (0.0, -267.5)
B9_GUARDS = (("MasterGuardW", -4, -90), ("MasterGuardE", 3, -90))


def box_bounds(x0, x1, z0, z1, inset=0.04):
    """World (cx, cz, sx, sz) of an inclusive cell rectangle, inset slightly under parapet overhang."""
    wx0 = x0 * CELL + inset
    wx1 = (x1 + 1) * CELL - inset
    wz0 = z0 * CELL + inset
    wz1 = (z1 + 1) * CELL - inset
    return (wx0 + wx1) * 0.5, (wz0 + wz1) * 0.5, wx1 - wx0, wz1 - wz0


# Skyscraper hull blocks: (name, x0, x1, z0, z1, height, top_y, material_id).
# Three alternating facade styles keep adjacent towers visually distinct across the skyline.
HULL_BLOCKS = (
    ("B1MainHull", -5, 4, -4, 3, 56.0, -1.02, "ShaderMaterial_facade_b1"),
    ("B1WingHull", -7, -6, -2, 2, 56.0, -1.02, "ShaderMaterial_facade_b1"),
    ("EastTowerHull", 7, 8, 1, 3, 56.0, -1.02, "ShaderMaterial_facade_b3"),
    ("B2MainHull", -6, 5, -17, -9, 56.0, -1.02, "ShaderMaterial_facade_b2"),
    ("B2WingHull", 6, 7, -15, -11, 56.0, -1.02, "ShaderMaterial_facade_b2"),
    ("B3MainHull", -4, 3, -29, -22, 56.0, -1.02, "ShaderMaterial_facade_b3"),
    ("B3TerraceHull", -4, 3, -34, -32, 56.0, -1.02, "ShaderMaterial_facade_b1"),
    # Hollow Atrium: 4 perimeter hulls so interior lit office windows line the central 12 m x 12 m shaft.
    ("B4HullW", 8, 11, -31, -20, 56.0, -1.02, "ShaderMaterial_facade_b2"),
    ("B4HullE", 16, 19, -31, -20, 56.0, -1.02, "ShaderMaterial_facade_b2"),
    ("B4HullN", 12, 15, -31, -28, 56.0, -1.02, "ShaderMaterial_facade_b2"),
    ("B4HullS", 12, 15, -23, -20, 56.0, -1.02, "ShaderMaterial_facade_b2"),
    ("B5ExitHull", 11, 15, -45, -43, 56.0, -1.02, "ShaderMaterial_facade_b1"),
    ("B5EastSniperHull", 17, 19, -42, -33, 56.0, -1.02, "ShaderMaterial_facade_b3"),
    ("B6SouthHull", 10, 17, -54, -50, 56.0, -1.02, "ShaderMaterial_facade_b3"),
    ("B6NorthHull", 10, 17, -64, -59, 56.0, -1.02, "ShaderMaterial_facade_b3"),
    ("B6SpireHull", 13, 14, -57, -56, 56.0, -1.02, "ShaderMaterial_facade_b2"),
    ("B7MainHull", -3, 5, -66, -57, 56.0, -1.02, "ShaderMaterial_facade_b1"),
    ("B7WestNorthHull", -7, -6, -65, -63, 56.0, -1.02, "ShaderMaterial_facade_b3"),
    ("B7WestSouthHull", -7, -6, -60, -58, 56.0, -1.02, "ShaderMaterial_facade_b3"),
    ("B8MainHull", -6, 5, -80, -71, 56.0, -1.02, "ShaderMaterial_facade_b2"),
    ("B9MainHull", -6, 5, -94, -85, 56.0, -1.02, "ShaderMaterial_facade_b3"),
    ("B9WingWHull", -8, -7, -91, -88, 56.0, -1.02, "ShaderMaterial_facade_b3"),
    ("B9WingEHull", 6, 7, -91, -88, 56.0, -1.02, "ShaderMaterial_facade_b3"),
    ("B10ExtractHull", -4, 3, -105, -99, 56.0, -1.02, "ShaderMaterial_facade_b1"),
)

# Distant non-colliding lower skyscrapers far below the mist sheet framing the entire skyline corridor.
DISTANT_TOWERS = (
    ("DistantWest1", -44.0, -25.0, -10.0, 18.0, 44.0, 20.0),
    ("DistantWest2", -52.0, -29.0, -42.0, 22.0, 40.0, 22.0),
    ("DistantWest3", -48.0, -26.0, -82.0, 20.0, 43.0, 20.0),
    ("DistantWest4", -52.0, -28.0, -135.0, 24.0, 41.0, 22.0),
    ("DistantWest5", -54.0, -25.0, -185.0, 22.0, 44.0, 24.0),
    ("DistantWest6", -50.0, -27.0, -235.0, 20.0, 42.0, 20.0),
    ("DistantWest7", -54.0, -24.0, -285.0, 24.0, 45.0, 22.0),
    ("DistantEast1", 44.0, -26.0, -8.0, 20.0, 43.0, 18.0),
    ("DistantEast2", 54.0, -24.0, -38.0, 22.0, 45.0, 24.0),
    ("DistantEast3", 84.0, -26.0, -78.0, 22.0, 43.0, 22.0),
    ("DistantEast4", 88.0, -28.0, -124.0, 24.0, 41.0, 24.0),
    ("DistantEast5", 82.0, -25.0, -172.0, 22.0, 44.0, 20.0),
    ("DistantEast6", 52.0, -27.0, -225.0, 22.0, 42.0, 22.0),
    ("DistantEast7", 54.0, -25.0, -278.0, 24.0, 44.0, 22.0),
    ("DistantMid1", 2.0, -29.0, -136.0, 22.0, 40.0, 22.0),
    ("DistantMid2", -24.0, -31.0, -142.0, 18.0, 38.0, 18.0),
    ("DistantNorth1", -36.0, -27.0, -338.0, 22.0, 42.0, 20.0),
    ("DistantNorth2", 0.0, -30.0, -346.0, 26.0, 39.0, 20.0),
    ("DistantNorth3", 36.0, -26.0, -340.0, 22.0, 43.0, 20.0),
)


def extra_sub_resources():
    return [
        """[sub_resource type="ShaderMaterial" id="ShaderMaterial_facade_b1"]
render_priority = 0
shader = ExtResource("facade_shader")
shader_parameter/roof_y = -1.0
shader_parameter/lit_ratio = 0.36
shader_parameter/emission_strength = 2.1
shader_parameter/seed_offset = 0.0""",
        """[sub_resource type="ShaderMaterial" id="ShaderMaterial_facade_b2"]
render_priority = 0
shader = ExtResource("facade_shader")
shader_parameter/wall_color = Color(0.19, 0.24, 0.33, 1)
shader_parameter/warm_window = Color(1, 0.80, 0.48, 1)
shader_parameter/cool_window = Color(0.48, 0.82, 1, 1)
shader_parameter/roof_y = -1.0
shader_parameter/lit_ratio = 0.40
shader_parameter/emission_strength = 2.25
shader_parameter/seed_offset = 23.0""",
        """[sub_resource type="ShaderMaterial" id="ShaderMaterial_facade_b3"]
render_priority = 0
shader = ExtResource("facade_shader")
shader_parameter/wall_color = Color(0.15, 0.18, 0.26, 1)
shader_parameter/warm_window = Color(0.98, 0.72, 0.38, 1)
shader_parameter/cool_window = Color(0.42, 0.88, 1, 1)
shader_parameter/roof_y = -1.0
shader_parameter/lit_ratio = 0.34
shader_parameter/emission_strength = 2.15
shader_parameter/seed_offset = 77.0""",
        """[sub_resource type="ShaderMaterial" id="ShaderMaterial_facade_distant"]
render_priority = 0
shader = ExtResource("facade_shader")
shader_parameter/wall_color = Color(0.06, 0.08, 0.13, 1)
shader_parameter/roof_y = -24.0
shader_parameter/lit_ratio = 0.28
shader_parameter/emission_strength = 1.35
shader_parameter/fade_start_depth = 10.0
shader_parameter/fade_end_depth = 42.0
shader_parameter/seed_offset = 51.0""",
        """[sub_resource type="ShaderMaterial" id="ShaderMaterial_streets"]
render_priority = -3
shader = ExtResource("streets_shader")
shader_parameter/fade_center = Vector2(18, -155)
shader_parameter/fade_start = 200.0
shader_parameter/fade_end = 380.0""",
        """[sub_resource type="ShaderMaterial" id="ShaderMaterial_mist_upper"]
render_priority = -1
shader = ExtResource("mist_shader")
shader_parameter/cloud_color = Color(0.12, 0.18, 0.32, 1)
shader_parameter/shade_color = Color(0.04, 0.07, 0.14, 1)
shader_parameter/sky_color = Color(0.02, 0.03, 0.07, 1)
shader_parameter/sky_opacity = 0.0
shader_parameter/coverage = 0.22
shader_parameter/softness = 0.16
shader_parameter/noise_scale = 0.026
shader_parameter/drift = Vector2(0.85, 0.22)""",
        """[sub_resource type="ShaderMaterial" id="ShaderMaterial_mist_lower"]
render_priority = -2
shader = ExtResource("mist_shader")
shader_parameter/cloud_color = Color(0.09, 0.13, 0.24, 1)
shader_parameter/shade_color = Color(0.03, 0.05, 0.10, 1)
shader_parameter/sky_color = Color(0.015, 0.024, 0.052, 1)
shader_parameter/sky_opacity = 0.22
shader_parameter/coverage = 0.34
shader_parameter/softness = 0.18
shader_parameter/noise_scale = 0.016
shader_parameter/drift = Vector2(0.45, 0.12)""",
        """[sub_resource type="ShaderMaterial" id="ShaderMaterial_helipad"]
render_priority = 0
shader = ExtResource("helipad_shader")""",
        """[sub_resource type="PlaneMesh" id="PlaneMesh_city"]
size = Vector2(860, 860)""",
        """[sub_resource type="PlaneMesh" id="PlaneMesh_helipad"]
material = SubResource("ShaderMaterial_helipad")
size = Vector2(11.2, 11.2)""",
        """[sub_resource type="Curve" id="Curve_b7_endless"]
_limits = [0.0, 6.0, 0.0, 1.0]
_data = [Vector2(0, 4.5), 0.0, 0.0, 0, 0, Vector2(1, 3.5), 0.0, 0.0, 0, 0]
point_count = 2""",
        """[sub_resource type="Curve" id="Curve_b8_holdout"]
_limits = [0.0, 6.0, 0.0, 1.0]
_data = [Vector2(0, 4.2), 0.0, 0.0, 0, 0, Vector2(1, 2.6), 0.0, 0.0, 0, 0]
point_count = 2""",
    ]


def add_hull_sub_resources(level):
    for name, x0, x1, z0, z1, height, _top_y, mat in HULL_BLOCKS:
        _cx, _cz, sx, sz = box_bounds(x0, x1, z0, z1)
        level.extra_sub_resources.append(
            f'[sub_resource type="BoxMesh" id="BoxMesh_{name}"]\n'
            f'material = SubResource("{mat}")\n'
            f"size = Vector3({fmt(sx)}, {fmt(height)}, {fmt(sz)})"
        )
    for name, _x, _top_y, _z, sx, sy, sz in DISTANT_TOWERS:
        level.extra_sub_resources.append(
            f'[sub_resource type="BoxMesh" id="BoxMesh_{name}"]\n'
            f'material = SubResource("ShaderMaterial_facade_distant")\n'
            f"size = Vector3({fmt(sx)}, {fmt(sy)}, {fmt(sz)})"
        )


def add_skyscraper_hulls(level):
    level.node("SkyscraperHulls", "Level", "Node3D")
    for name, x0, x1, z0, z1, height, top_y, _mat in HULL_BLOCKS:
        cx, cz, _sx, _sz = box_bounds(x0, x1, z0, z1)
        level.node(name, "Level/SkyscraperHulls", "MeshInstance3D", props={
            "transform": tf(cx, top_y - height * 0.5, cz),
            "cast_shadow": "0",
            "mesh": f'SubResource("BoxMesh_{name}")',
        })


def add_metallic_bridge_nodes(level):
    """Places 2x4 metallic bridge bays for all standard bridges (NS and EW), plus Section 5's two 1-tile
    sinking parallel entry bays (`ParallelEntryWest`, `ParallelEntryEast`) scaled to 2.2 m wide."""
    level.node("Bridges", "Level", "Node")
    for number, orient, cells, _open_edges, _mid, meta in BRIDGE_SPECS:
        for name, (cx, cz) in zip(level.platforms[number], cells):
            wx, wz = world(cx, cz)
            if orient == "NS":
                x_west = meta[0]
                basis = IDENTITY if cx == x_west else FACE_SOUTH
            else:
                z_north = meta[0]
                basis = ROT_M90 if cz == z_north else ROT_P90
            level.node(name, "Level/Bridges", instance="bridge", props={
                "transform": tf(wx, BRIDGE_Y, wz, basis),
            })
    entry_z = (PARALLEL_ENTRY_ROW + 0.5) * CELL
    level.node("ParallelEntryWest", "Level/Bridges", instance="bridge", props={
        "transform": tf(PARALLEL_WEST_X, BRIDGE_Y, entry_z, PARALLEL_WEST_BASIS),
    })
    level.node("ParallelEntryEast", "Level/Bridges", instance="bridge", props={
        "transform": tf(PARALLEL_EAST_X, BRIDGE_Y, entry_z, PARALLEL_EAST_BASIS),
    })
    exit_z = (PARALLEL_EXIT_ROW + 0.5) * CELL
    level.node("ParallelExitWest", "Level/Bridges", instance="bridge", props={
        "transform": tf(PARALLEL_WEST_X, BRIDGE_Y, exit_z, PARALLEL_WEST_BASIS),
    })
    level.node("ParallelExitEast", "Level/Bridges", instance="bridge", props={
        "transform": tf(PARALLEL_EAST_X, BRIDGE_Y, exit_z, PARALLEL_EAST_BASIS),
    })


def add_parallel_bridges(level):
    """Permanent 1-tile parallel steel catwalks (2.2 m wide each, 1.6 m chasm between) running 30 m North
    past the sinking entry bays to B5_EXIT_PAD. Seamless StaticBody3D colliders + real bridge bay models."""
    deck_top_y = -0.9928
    deck_mid_z = (PARALLEL_DECK_ROWS[0] + PARALLEL_DECK_ROWS[-1] + 1) * 0.5 * CELL
    level.node("ParallelBridges", "Level", "Node3D")
    for side, wx, basis in (
        ("West", PARALLEL_WEST_X, PARALLEL_WEST_BASIS),
        ("East", PARALLEL_EAST_X, PARALLEL_EAST_BASIS),
    ):
        body = f"ParallelDeck{side}"
        level.node(body, "Level/ParallelBridges", "StaticBody3D", props={
            "transform": tf(wx, deck_top_y, deck_mid_z),
            "collision_layer": "4",
            "collision_mask": "0",
            "metadata/footstep_surface": '&"metal"',
        })
        level.node("CollisionShape3D", f"Level/ParallelBridges/{body}", "CollisionShape3D", props={
            "transform": tf(0, -0.36, 0),
            "shape": 'SubResource("BoxShape3D_parallel_deck")',
        })
        for idx, cz in enumerate(PARALLEL_DECK_ROWS, 1):
            bay_z = (cz + 0.5) * CELL
            level.node(f"Bay{side}{idx}", "Level/ParallelBridges", instance="bridge_model", props={
                "transform": tf(wx, deck_top_y, bay_z, basis),
            })
    for idx, lz in enumerate((-99.0, -110.5, -122.0), 1):
        level.node(f"ParallelWashLight{idx}", "Level/ParallelBridges", "OmniLight3D", props={
            "transform": tf(PARALLEL_MID_X, 2.2, lz),
            "light_color": "Color(0.66, 0.84, 1, 1)",
            "light_energy": "0.5",
            "omni_range": "10.0",
        })


def add_bridge_framing(level):
    """Bolted steel thresholds, portal stanchions, facade struts, and wash lights for all 9 bridges."""
    level.node("BridgeFraming", "Level", "Node3D")
    light_idx = 0
    for number, orient, _cells, _open_edges, (mid_x, mid_z), _meta in BRIDGE_SPECS:
        frame_name = "Framing" if number == 1 else f"Framing{number}"
        basis = IDENTITY if orient == "NS" else ROT_P90
        level.node(frame_name, "Level/BridgeFraming", instance="bridge_framing", props={
            "transform": tf(mid_x, 0, mid_z, basis),
        })
        offsets = ((0, 3.0), (0, -3.0)) if orient == "NS" else ((-3.0, 0), (3.0, 0))
        for dx, dz in offsets:
            light_idx += 1
            level.node(f"BridgeWashLight{light_idx}", "Level/BridgeFraming", "OmniLight3D", props={
                "transform": tf(round(mid_x + dx, 3), 2.2, round(mid_z + dz, 3)),
                "light_color": "Color(0.66, 0.84, 1, 1)",
                "light_energy": "0.45",
                "omni_range": "8.5",
            })


def add_rooftop_props(level):
    """Colliding rooftop equipment under NavigationRegion3D (`bake_walkways`) so navmesh carves around them."""
    level.node("RooftopProps", "Level/NavigationRegion3D", "Node3D", props={
        "metadata/bake_walkways": "true",
    })

    # Stairwell access bulkheads (doors & warm sconces face south toward camera).
    penthouses = (
        ("PenthouseB1", -10.5, -8.8),
        ("PenthouseB2", 11.8, -47.2),
        ("PenthouseB3", -9.5, -66.5),
        ("PenthouseB4", 56.5, -60.5),
        ("PenthouseB5East", 57.5, -122.5),
        ("PenthouseB6", 50.5, -188.5),
        ("PenthouseB7", 14.5, -171.5),
        ("PenthouseB8", -14.5, -214.0),
        ("PenthouseB9W", -14.0, -278.5),
        ("PenthouseB9E", 14.0, -278.5),
    )
    for name, px, pz in penthouses:
        level.node(name, "Level/NavigationRegion3D/RooftopProps", instance="penthouse", props={
            "transform": tf(px, FLOOR_TOP, pz),
        })

    # Galvanized HVAC air-handling units with spinning fans along wings and corners.
    hvacs = (
        ("HvacB1West", -18.0, 1.5, ROT_M90),
        ("HvacB1East1", 11.2, -4.5, IDENTITY),
        ("HvacB1East2", 11.2, 3.2, IDENTITY),
        ("HvacB2West1", -13.8, -45.5, IDENTITY),
        ("HvacB2West2", -10.2, -46.2, IDENTITY),
        ("HvacB2SouthEast", 13.5, -28.0, IDENTITY),
        ("HvacB3NW", -9.2, -83.5, IDENTITY),
        ("HvacB3SE", 9.2, -66.5, IDENTITY),
        ("HvacB4SW", 28.5, -61.0, IDENTITY),
        ("HvacB5ExitW", 35.2, -132.5, IDENTITY),
        ("HvacB5East1", 57.5, -101.0, IDENTITY),
        ("HvacB5East2", 57.5, -111.5, IDENTITY),
        ("HvacB6SW", 33.5, -150.5, IDENTITY),
        ("HvacB6SE", 50.5, -150.5, IDENTITY),
        ("HvacB7NE", 14.0, -194.5, IDENTITY),
        ("HvacB8SE", 14.0, -214.0, IDENTITY),
        ("HvacB9SW", -14.5, -256.0, IDENTITY),
        ("HvacB9SE", 14.5, -256.0, IDENTITY),
    )
    for name, hx, hz, basis in hvacs:
        level.node(name, "Level/NavigationRegion3D/RooftopProps", instance="hvac", props={
            "transform": tf(hx, FLOOR_TOP, hz, basis),
        })

    # ShotCover neon billboards (block both Shuriken and Kunai).
    cover_panels = (
        # Section 1: East Tower billboard (exact prototype name & coords).
        ("CoverPanel", B1_COVER[0], B1_COVER[1], PANEL_FACE_WEST),
        # Section 3: Twin South-facing billboards on North Peeker Terrace.
        ("CoverB3W", -5.5, -93.8, PANEL_FACE_SOUTH),
        ("CoverB3E", 5.5, -93.8, PANEL_FACE_SOUTH),
        # Section 5: Four West-facing ShotCover billboards lining the separate East Sniper Building.
        *(
            (f"CoverB5_{idx}", B5_COVER_X, pz, PANEL_FACE_WEST)
            for idx, pz in enumerate(B5_PEEKER_ZS, 1)
        ),
        # Section 6: Central Sniper Spire billboard facing South toward landing tower.
        ("CoverB6Spire", 41.986, -165.94, PANEL_FACE_SOUTH),
        # Section 7: Twin East-facing billboards on detached West Peeker Spires.
        ("CoverB7WN", -15.8, -190.44, PANEL_FACE_EAST),
        ("CoverB7WS", -15.8, -175.44, PANEL_FACE_EAST),
        # Section 8: Flanking broadcast deck tactical billboards.
        ("CoverB8W", -12.5, -225.0, PANEL_FACE_EAST),
        ("CoverB8E", 12.5, -225.0, PANEL_FACE_WEST),
    )
    for name, cx, cz, basis in cover_panels:
        level.node(name, "Level/NavigationRegion3D/RooftopProps", instance="cover_panel", props={
            "transform": tf(cx, FLOOR_TOP, cz, basis),
        })

    # Glowing glass atrium skylights.
    skylights = (
        ("SkylightB2East", 20.6, -37.5),
        ("SkylightB2West", -13.2, -32.5),
        ("SkylightB4NW", 28.0, -86.5),
        ("SkylightB4NE", 55.5, -86.5),
        ("SkylightB5ExitE", 46.2, -132.8),
        ("SkylightB6N", 42.0, -188.0),
        ("SkylightB7N", 6.0, -193.5),
        ("SkylightB7S", 6.0, -172.5),
        ("SkylightB8W", -8.5, -225.0),
        ("SkylightB8E", 8.5, -225.0),
        ("SkylightB9W", -21.0, -267.0),
        ("SkylightB9E", 21.0, -267.0),
    )
    for name, sx, sz in skylights:
        level.node(name, "Level/NavigationRegion3D/RooftopProps", instance="skylight", props={
            "transform": tf(sx, FLOOR_TOP, sz),
        })


def add_rooftop_details(level):
    """Non-colliding helipads, bridge approach lamps, comms masts, and corner aviation beacons."""
    level.node("RooftopDetails", "Level", "Node3D")

    # Two glowing helipads: Building 2 (Corporate Helipad) and Building 10 (Extraction Helipad).
    for suffix, hx, hz in (("", 0.0, -37.5), ("Extract", 0.0, -304.4)):
        level.node(f"HelipadMarking{suffix}", "Level/RooftopDetails", "MeshInstance3D", props={
            "transform": tf(hx, FLOOR_TOP + 0.015, hz),
            "cast_shadow": "0",
            "mesh": 'SubResource("PlaneMesh_helipad")',
        })
        level.node(f"HelipadLights{suffix}", "Level/RooftopDetails", instance="helipad_lights", props={
            "transform": tf(hx, FLOOR_TOP, hz),
        })

    # Architectural bollard lights flanking every bridge threshold + twin skywalk entrances.
    lamp_idx = 0
    for _number, orient, _cells, _open_edges, (mid_x, mid_z), _meta in BRIDGE_SPECS:
        if orient == "NS":
            coords = (
                (mid_x - 4.0, mid_z + 7.2), (mid_x + 4.0, mid_z + 7.2),
                (mid_x - 4.0, mid_z - 7.2), (mid_x + 4.0, mid_z - 7.2),
            )
        else:
            coords = (
                (mid_x - 7.2, mid_z - 4.0), (mid_x - 7.2, mid_z + 4.0),
                (mid_x + 7.2, mid_z - 4.0), (mid_x + 7.2, mid_z + 4.0),
            )
        for lx, lz in coords:
            lamp_idx += 1
            level.node(f"BridgeLamp{lamp_idx}", "Level/RooftopDetails", instance="light_post", props={
                "transform": tf(round(lx, 2), FLOOR_TOP, round(lz, 2)),
            })

    extra_lamps = (
        ("ParallelLampSW", 37.1, -91.8), ("ParallelLampSE", 45.7, -91.8),
        ("ParallelLampNW", 37.1, -127.2), ("ParallelLampNE", 45.7, -127.2),
        ("SkywalkLampSW", 32.99, -160.8), ("SkywalkLampSE", 50.98, -160.8),
        ("SkywalkLampNW", 32.99, -175.1), ("SkywalkLampNE", 50.98, -175.1),
        ("ExtractLampSW", -8.0, -297.5), ("ExtractLampSE", 8.0, -297.5),
        ("ExtractLampNW", -8.0, -311.2), ("ExtractLampNE", 8.0, -311.2),
    )
    for name, lx, lz in extra_lamps:
        level.node(name, "Level/RooftopDetails", instance="light_post", props={
            "transform": tf(lx, FLOOR_TOP, lz),
        })

    # Tall rooftop comms masts + pulsing red tip beacons.
    masts = (
        ("CommsMast", -9.5, -50.2),
        ("CommsMastB4", 58.2, -91.2),
        ("CommsMastB5East", 58.5, -97.5),
        ("CommsMastB8W", -15.5, -237.5),
        ("CommsMastB8E", 15.5, -237.5),
        ("CommsMastB9W", -22.2, -271.2),
        ("CommsMastB9E", 22.2, -271.2),
        ("CommsMastExtractW", -10.5, -313.2),
        ("CommsMastExtractE", 10.5, -313.2),
    )
    for name, mx, mz in masts:
        level.node(name, "Level/RooftopDetails", instance="comms_mast", props={
            "transform": tf(mx, FLOOR_TOP, mz),
        })
        level.node(f"{name}Beacon", "Level/RooftopDetails", instance="beacon", props={
            "transform": tf(mx, FLOOR_TOP + 6.65, mz),
        })

    # Pulsing red aviation warning beacons perched on outer parapet corners of every skyscraper.
    coping_top = -0.66
    corner_beacons = (
        # B1 + EastTower
        (-14.82, -11.82), (14.82, -11.82), (-14.82, 11.82), (14.82, 11.82),
        (-20.82, -5.82), (-20.82, 8.82), (26.82, 3.18), (26.82, 11.82),
        # B2
        (-17.82, -24.16), (17.82, -24.16), (-17.82, -50.80), (17.82, -50.80),
        (23.80, -30.16), (23.80, -44.80),
        # B3 + North Terrace
        (-11.82, -63.16), (11.82, -63.16), (-11.82, -86.80), (11.82, -86.80),
        (-11.82, -101.80), (11.82, -101.80),
        # B4 outer + inner lightwell corners
        (24.16, -57.16), (59.80, -57.16), (24.16, -92.80), (59.80, -92.80),
        (36.16, -69.16), (47.80, -69.16), (36.16, -80.80), (47.80, -80.80),
        # B5 Exit Pad + detached East Sniper Building
        (33.16, -126.14), (47.80, -126.14), (33.16, -134.78), (47.80, -134.78),
        (51.16, -96.14), (59.80, -96.14), (51.16, -125.78), (59.80, -125.78),
        # B6 + Center Spire
        (30.16, -147.12), (53.80, -147.12), (30.16, -191.76), (53.80, -191.76),
        (39.16, -170.76), (44.80, -170.76),
        # B7 + Twin West Spires
        (-8.82, -168.12), (17.82, -168.12), (-8.82, -197.76), (17.82, -197.76),
        (-20.82, -194.76), (-20.82, -171.12),
        # B8
        (-17.82, -210.10), (17.82, -210.10), (-17.82, -239.74), (17.82, -239.74),
        # B9 Crown + Wings
        (-17.82, -252.08), (17.82, -252.08), (-17.82, -281.72), (17.82, -281.72),
        (-23.82, -261.08), (23.82, -261.08),
        # B10 Extraction Helipad
        (-11.82, -294.08), (11.82, -294.08), (-11.82, -314.72), (11.82, -314.72),
    )
    for idx, (bx, bz) in enumerate(corner_beacons, 1):
        level.node(f"CornerBeacon{idx}", "Level/RooftopDetails", instance="beacon", props={
            "transform": tf(bx, coping_top, bz),
        })


def add_night_cityscape(level):
    """Glowing street grid 68 m down, drifting mist sheets, and lower background towers across the skyline."""
    level.node("NightCityscape", "Level", "Node3D")
    cx, cz = 18.0, -155.0
    level.node("StreetGrid", "Level/NightCityscape", "MeshInstance3D", props={
        "transform": tf(cx, -68.0, cz),
        "cast_shadow": "0",
        "mesh": 'SubResource("PlaneMesh_city")',
        "material_override": 'SubResource("ShaderMaterial_streets")',
    })
    level.node("NightMistLower", "Level/NightCityscape", "MeshInstance3D", props={
        "transform": tf(cx, -42.0, cz),
        "cast_shadow": "0",
        "mesh": 'SubResource("PlaneMesh_city")',
        "material_override": 'SubResource("ShaderMaterial_mist_lower")',
    })
    level.node("NightMistUpper", "Level/NightCityscape", "MeshInstance3D", props={
        "transform": tf(cx, -21.0, cz),
        "cast_shadow": "0",
        "mesh": 'SubResource("PlaneMesh_city")',
        "material_override": 'SubResource("ShaderMaterial_mist_upper")',
    })
    for name, tx, top_y, tz, sx, sy, sz in DISTANT_TOWERS:
        level.node(name, "Level/NightCityscape", "MeshInstance3D", props={
            "transform": tf(tx, top_y - sy * 0.5, tz),
            "cast_shadow": "0",
            "mesh": f'SubResource("BoxMesh_{name}")',
        })
        level.node(f"{name}Beacon", "Level/NightCityscape", instance="beacon", props={
            "transform": tf(tx + sx * 0.44, top_y, tz + sz * 0.44),
        })


def add_peeker(level, group, name, wx, wz, basis, peek_axis="z"):
    """Adds a NinjaPeeker, overriding peek_offsets to ±2.2 m along X when hiding behind a North/South panel."""
    level.ninja_peeker(group, name, wx, wz, basis)
    if peek_axis != "x":
        return
    level.node("NinjaBehavior", f"Enemies/{group}/InstancedEnemies/{name}", props={
        "peek_offsets": "Array[Vector3]([Vector3(2.2, 0, 0), Vector3(-2.2, 0, 0)])",
    })


def add_ninja_survival(level, name, spawn_cells, duration, curve_id, max_alive, endless=False, show_timer=True):
    """Adds a SurvivalEnemyGroup spawning live Ninjas from the given floor cells."""
    props = {
        "script": 'ExtResource("survival_group")',
        "enemy_scene": 'ExtResource("ninja")',
        "spawn_interval_curve": f'SubResource("{curve_id}")',
        "fight_duration": fmt(duration),
        "max_alive": str(max_alive),
    }
    if endless:
        props["endless"] = "true"
    if not show_timer:
        props["show_timer_ui"] = "false"
    level.node(name, "Enemies", "Node3D", props=props)
    level.node("Enemies", f"Enemies/{name}", "Node3D")
    level.node("SpawnPoints", f"Enemies/{name}", "Node3D")
    for idx, (cx, cz) in enumerate(spawn_cells, 1):
        wx, wz = world(cx, cz)
        level.node(f"Node3D{idx}", f"Enemies/{name}/SpawnPoints", "Node3D", props={
            "transform": tf(wx, 0, wz, FACE_SOUTH),
        })


def add_offensive_event(level, name, group, next_event=None):
    props = {
        "script": 'ExtResource("change_behavior")',
        "enemy_group": f'NodePath("../../../Enemies/{group}")',
    }
    paths = ["enemy_group"]
    if next_event:
        props["next_event"] = f'NodePath("../{next_event}")'
        paths.append("next_event")
    level.node(name, "Level/Events", "Node", paths=paths, props=props)


def build_checkpoints():
    """Generates Checkpoint..Checkpoint10 cleanly from the section progression order."""
    section_groups = (
        ["Building1"],
        ["Building2"],
        ["Building3"],
        ["Building4"],
        ["Building5"],
        ["Building6"],
        ["B7Peekers", "B7EndlessNinjas"],
        ["Building8Holdout"],
        ["Building9"],
    )
    section_areas = (
        ["PeekerApproach"],
        ["NorthBuildingLanding"],
        ["Building3Landing"],
        ["Building4Landing"],
        ["SinglePlayerParallelWest", "SinglePlayerParallelEast", "Building5Landing"],
        ["Building6Landing"],
        ["Building7Landing", "B7SpiresApproach"],
        ["Building8Landing"],
        ["Building9Landing"],
    )
    parallel_mid_cx = PARALLEL_MID_X / CELL - 0.5
    spots = (
        ("Checkpoint", SPAWN_B1[0], SPAWN_B1[1], NORTH_MARKERS),
        ("Checkpoint2", -0.5, -2.5, NORTH_MARKERS),              # B1 cleared, facing Bridge 1 (N)
        ("Checkpoint3", -0.5, -15.0, NORTH_MARKERS),             # B2 cleared, facing Bridge 2 (N)
        ("Checkpoint4", 1.5, -25.5, EAST_MARKERS),               # B3 cleared, facing Bridge 3 (E)
        ("Checkpoint5", parallel_mid_cx, -29.5, PARALLEL_MARKERS),  # B4 cleared, Shooter L / Front R before parallel rails
        ("Checkpoint6", 13.5, -44.1, NORTH_MARKERS),             # B5 cleared, on Exit Pad facing Bridge 5 (N)
        ("Checkpoint7", 11.5, -61.5, WEST_MARKERS),              # B6 cleared, facing Bridge 6 (W)
        ("Checkpoint8", -0.5, -64.5, NORTH_MARKERS),             # B7 cleared, facing Bridge 7 (N)
        ("Checkpoint9", -0.5, -78.5, NORTH_MARKERS),             # B8 cleared, facing Bridge 8 (N)
        ("Checkpoint10", -0.5, -92.5, NORTH_MARKERS),            # B9 cleared, facing Bridge 9 (N)
    )
    entries = []
    for index, (name, cx, cz, markers) in enumerate(spots):
        defeated = [g for groups in section_groups[:index] for g in groups]
        reset = [g for groups in section_groups[index:] for g in groups]
        done = [a for areas in section_areas[:index] for a in areas]
        react = [a for areas in section_areas[index:] for a in areas]
        events = []
        for b in range(1, index):
            if b == 4:
                events.extend(["CloseParallelWest", "CloseParallelEast"])
            else:
                events.append(f"CloseBridge{b}")
        if index >= 1:
            events.append(f"OpenBridge{index}")
        arrays = {}
        if events:
            arrays["events_completed"] = [f"../../Level/Events/{e}" for e in events]
        if reset:
            arrays["enemy_groups_reset"] = [f"../../Enemies/{g}" for g in reset]
        if defeated:
            arrays["enemy_groups_defeated"] = [f"../../Enemies/{g}" for g in defeated]
        if react:
            arrays["areas_to_reactivate"] = [f"../../Level/Areas/{a}" for a in react]
        if done:
            arrays["areas_already_activated"] = [f"../../Level/Areas/{a}" for a in done]
        entries.append((name, cx, cz, arrays, markers))
    return entries


def main():
    level = Level(
        OUT,
        palette="rooftops",
        weapon="shuriken_launcher",
        deco_seed=1,
        floor_seed=1,
        follow_offset="Vector3(0, 8.4, 3.6)",
        music="cyber_noir",
    )
    level.use_rooftops()
    level.extra_ext += [
        ("PackedScene", None, "res://src/enemy/enemy_ninja_boss.tscn", "ninja_boss"),
        ("PackedScene", None, "res://assets/models/rooftops/rooftop_metal_bridge_platform.glb", "bridge_model"),
        ("Script", None, "res://src/world/elements/single_player_area_trigger.gd", "single_player"),
        ("Script", None, "res://src/events/groups_defeated_gate.gd", "groups_gate"),
        ("Script", None, "res://src/events/stop_survival_event.gd", "stop_survival"),
    ]
    level.curve = (2.0, 1.0)
    level.boxes = {
        "fall": (460, 1, 560),
        "landing": (12, 3, 5),
        "landing_ew": (5, 3, 12),
        "peeker_approach": (12, 3, 12),
        "parallel_deck": (PARALLEL_WIDTH, 0.72, len(PARALLEL_DECK_ROWS) * CELL),
        "parallel_lane": (2.0, 3, 2.6),
        "parallel_wake": (7.5, 3, 5.0),
        "b7_spires_approach": (15, 3, 24),
        "end": (12, 4, 12),
    }
    level.extra_sub_resources.extend(extra_sub_resources())
    add_hull_sub_resources(level)

    level.add_shell()
    level.nodes[0] += "\nskip_save = true"

    level.set_bridges(BRIDGES)

    # ---- Enemies (Sections 1..9). ----
    level.enemy_group("Building1")
    for name, cx, cz in B1_NINJAS:
        level.ninja("Building1", name, cx, cz)
    add_peeker(level, "Building1", "BillboardNinja", B1_PEEKER[0], B1_PEEKER[1], FACE_WEST_LEGACY, "z")

    level.enemy_group("Building2", spawn_on_trigger=True)
    for name, cx, cz in B2_NINJAS:
        level.ninja("Building2", name, cx, cz)

    level.enemy_group("Building3", spawn_on_trigger=True)
    for name, cx, cz in B3_NINJAS:
        level.ninja("Building3", name, cx, cz)
    for name, wx, wz, basis, axis in B3_PEEKERS:
        add_peeker(level, "Building3", name, wx, wz, basis, axis)

    level.enemy_group("Building4", spawn_on_trigger=True)
    for name, cx, cz in B4_NINJAS:
        level.ninja("Building4", name, cx, cz)

    level.enemy_group("Building5", spawn_on_trigger=True)
    for name, wx, wz, basis, axis in B5_PEEKERS:
        add_peeker(level, "Building5", name, wx, wz, basis, axis)

    level.enemy_group("Building6", spawn_on_trigger=True)
    for name, cx, cz in B6_NINJAS:
        level.ninja("Building6", name, cx, cz)
    for name, wx, wz, basis, axis in B6_PEEKERS:
        add_peeker(level, "Building6", name, wx, wz, basis, axis)

    level.enemy_group("B7Peekers", spawn_on_trigger=True)
    for name, wx, wz, basis, axis in B7_PEEKERS:
        add_peeker(level, "B7Peekers", name, wx, wz, basis, axis)
    add_ninja_survival(
        level, "B7EndlessNinjas", B7_ENDLESS_SPAWNS, duration=20.0,
        curve_id="Curve_b7_endless", max_alive=3, endless=True, show_timer=False,
    )

    add_ninja_survival(
        level, "Building8Holdout", B8_HOLDOUT_SPAWNS, duration=B8_HOLDOUT_DURATION,
        curve_id="Curve_b8_holdout", max_alive=6, endless=False, show_timer=True,
    )

    level.enemy_group("Building9", spawn_on_trigger=True)
    level.node("ShurikenMaster", "Enemies/Building9/InstancedEnemies", instance="ninja_boss", props={
        "transform": tf(BOSS_POS[0], 0, BOSS_POS[1], FACE_SOUTH),
        "is_offensive": "false",
    })
    for name, cx, cz in B9_GUARDS:
        level.ninja("Building9", name, cx, cz)

    # ---- Checkpoints (Checkpoint..Checkpoint10). ----
    level.checkpoints(build_checkpoints(), setter_marker=NORTH_MARKERS[0], shooter_marker=NORTH_MARKERS[1])

    # ---- Terrain, Props, Hulls, Bridges, Details, Cityscape. ----
    level.add_rooftop_terrain(FLOOR, OPEN_PARAPET_EDGES, fall_z=-155, fall_y=-17)
    # Centre FallArea X over the winding skyline (x: -24..+60 -> mid +18).
    for idx, node_text in enumerate(level.nodes):
        if '[node name="CollisionShape3D" type="CollisionShape3D" parent="Level/FallArea"]' in node_text:
            level.nodes[idx] = node_text.replace("0, 4.5283, -155", "18, 4.5283, -155")
            break
    add_rooftop_props(level)
    add_skyscraper_hulls(level)
    add_bridge_framing(level)
    add_rooftop_details(level)
    add_night_cityscape(level)

    # ---- Bridge & Combat Events. ----
    wake_after_close = {
        1: "WakeBuilding2",
        2: "WakeBuilding3",
        3: "WakeBuilding4",
        5: "WakeBuilding6",
        6: "WakeB7Peekers",
        7: "StartB8Holdout",
        8: "WakeBuilding9",
    }
    for number in BRIDGES:
        level.bridge_event(f"OpenBridge{number}", number, camera_focus=False)
        if number in wake_after_close:
            level.bridge_event(f"CloseBridge{number}", number, close=True, next_event=wake_after_close[number])

    # Section 5 parallel 1-tile bridge entry gates: OpenBridge4 raises both; each lane's single-player trigger sinks its own.
    level.node("OpenBridge4", "Level/Events", "Node", paths=["platforms"], props={
        "script": 'ExtResource("toggle_bridge")',
        "platforms": node_paths(["../../Bridges/ParallelEntryWest", "../../Bridges/ParallelEntryEast"]),
        "platform_animation_stagger_seconds": "0.0",
        "use_camera_focus": "false",
    })
    for side in ("West", "East"):
        level.node(f"CloseParallel{side}", "Level/Events", "Node", paths=["platforms"], props={
            "script": 'ExtResource("toggle_bridge")',
            "platforms": node_paths([f"../../Bridges/ParallelEntry{side}"]),
            "platform_animation_stagger_seconds": "0.0",
            "use_camera_focus": "false",
            "event_type": "1",
        })
    level.node("OpenParallelExit", "Level/Events", "Node", paths=["platforms"], props={
        "script": 'ExtResource("toggle_bridge")',
        "platforms": node_paths(["../../Bridges/ParallelExitWest", "../../Bridges/ParallelExitEast"]),
        "platform_animation_stagger_seconds": "0.0",
        "use_camera_focus": "false",
    })

    add_metallic_bridge_nodes(level)
    add_parallel_bridges(level)

    add_offensive_event(level, "WakeBuilding2", "Building2")
    add_offensive_event(level, "WakeBuilding3", "Building3")
    add_offensive_event(level, "WakeBuilding4", "Building4")
    add_offensive_event(level, "WakeBuilding5", "Building5")
    add_offensive_event(level, "WakeBuilding6", "Building6")
    add_offensive_event(level, "WakeB7Peekers", "B7Peekers", next_event="StartB7Endless")
    add_offensive_event(level, "StartB7Endless", "B7EndlessNinjas")
    add_offensive_event(level, "StartB8Holdout", "Building8Holdout")
    add_offensive_event(level, "WakeBuilding9", "Building9")

    level.node("StopB7Ninjas", "Level/Events", "Node", paths=["survival_group"], props={
        "script": 'ExtResource("stop_survival")',
        "survival_group": 'NodePath("../../../Enemies/B7EndlessNinjas")',
    })
    level.node("B7ClearedGate", "Level/Events", "Node", paths=["next_event", "groups", "checkpoint"], props={
        "script": 'ExtResource("groups_gate")',
        "next_event": 'NodePath("../OpenBridge7")',
        "groups": node_paths(["../../../Enemies/B7Peekers", "../../../Enemies/B7EndlessNinjas"]),
        "checkpoint": 'NodePath("../../../CheckpointManager/Checkpoint8")',
    })
    level.node("LevelFinished", "Level/Events", "Node", props={"script": 'ExtResource("finished")'})

    # Camera focal points ONLY for detached enemy towers that cannot be walked to.
    level.add_focus({
        "Tower": (7, 8, 3, 1),          # Section 1: East Tower
        "B3North": (-4, 3, -27, -34),   # Section 3: North Peeker Terrace
        "B7Spires": (-7, -2, -58, -65), # Section 7: Twin West Peeker Spires
    })

    # ---- Triggers & End Area. ----
    parallel_mid_cx = PARALLEL_MID_X / CELL - 0.5
    level.add_triggers((
        ("NorthBuildingLanding", -0.5, -9.8, "landing"),
        ("PeekerApproach", 2.5, 1.5, "peeker_approach"),
        ("Building3Landing", -0.5, -22.8, "landing"),
        ("Building4Landing", 9.2, -25.5, "landing_ew"),
        ("Building5Landing", parallel_mid_cx, -33.34, "parallel_wake"),
        ("Building6Landing", 13.5, -50.8, "landing"),
        ("Building7Landing", 4.0, -61.5, "landing_ew"),
        ("B7SpiresApproach", -1.0, -61.5, "b7_spires_approach"),
        ("Building8Landing", -0.5, -71.8, "landing"),
        ("Building9Landing", -0.5, -85.8, "landing"),
    ))
    for side, wx in (("West", PARALLEL_WEST_X), ("East", PARALLEL_EAST_X)):
        trig = f"SinglePlayerParallel{side}"
        level.node(trig, "Level/Areas", "Area3D", props={
            "transform": tf(wx, 0, -97.6),
            "script": 'ExtResource("single_player")',
        })
        level.node("CollisionShape3D", f"Level/Areas/{trig}", "CollisionShape3D", props={
            "shape": 'SubResource("BoxShape3D_parallel_lane")',
        })
    level.add_end_area(-0.5, -102.0)

    wx, wz = world(*SPAWN_B1)
    level.add_weapon("ShurikenLauncher", tf(wx, 0.593, wz))
    level.add_audio_and_hint()

    # ---- Signal Connections. ----
    # Section 1
    for corner in CORNERS:
        level.connect("all_players_inside", AREAS + "PeekerApproach", EVENTS + f"FocusTower{corner}")
    level.connect("enemies_defeated", GROUPS + "Building1", "CheckpointManager/Checkpoint2", "_trigger_checkpoint")
    level.connect("enemies_defeated", GROUPS + "Building1", EVENTS + "OpenBridge1")
    level.connect("enemies_defeated", GROUPS + "Building1", EVENTS + "UnfocusCamera")

    # Section 2
    level.connect("all_players_inside", AREAS + "NorthBuildingLanding", EVENTS + "CloseBridge1")
    level.connect("enemies_defeated", GROUPS + "Building2", "CheckpointManager/Checkpoint3", "_trigger_checkpoint")
    level.connect("enemies_defeated", GROUPS + "Building2", EVENTS + "OpenBridge2")

    # Section 3
    level.connect("all_players_inside", AREAS + "Building3Landing", EVENTS + "CloseBridge2")
    for corner in CORNERS:
        level.connect("all_players_inside", AREAS + "Building3Landing", EVENTS + f"FocusB3North{corner}")
    level.connect("enemies_defeated", GROUPS + "Building3", "CheckpointManager/Checkpoint4", "_trigger_checkpoint")
    level.connect("enemies_defeated", GROUPS + "Building3", EVENTS + "OpenBridge3")
    level.connect("enemies_defeated", GROUPS + "Building3", EVENTS + "UnfocusCamera")

    # Section 4
    level.connect("all_players_inside", AREAS + "Building4Landing", EVENTS + "CloseBridge3")
    level.connect("enemies_defeated", GROUPS + "Building4", "CheckpointManager/Checkpoint5", "_trigger_checkpoint")
    level.connect("enemies_defeated", GROUPS + "Building4", EVENTS + "OpenBridge4")

    # Section 5 (Parallel 1-tile bridges: each entry bay sinks when one player steps onto its bridge;
    # both players on the parallel bridges wake the 4 East Sniper Building peekers).
    level.connect("player_inside", AREAS + "SinglePlayerParallelWest", EVENTS + "CloseParallelWest")
    level.connect("player_inside", AREAS + "SinglePlayerParallelEast", EVENTS + "CloseParallelEast")
    level.connect("all_players_inside", AREAS + "Building5Landing", EVENTS + "WakeBuilding5")
    level.connect("enemies_defeated", GROUPS + "Building5", "CheckpointManager/Checkpoint6", "_trigger_checkpoint")
    level.connect("enemies_defeated", GROUPS + "Building5", EVENTS + "OpenParallelExit")
    level.connect("enemies_defeated", GROUPS + "Building5", EVENTS + "OpenBridge5")

    # Section 6
    level.connect("all_players_inside", AREAS + "Building6Landing", EVENTS + "CloseBridge5")
    level.connect("enemies_defeated", GROUPS + "Building6", "CheckpointManager/Checkpoint7", "_trigger_checkpoint")
    level.connect("enemies_defeated", GROUPS + "Building6", EVENTS + "OpenBridge6")

    # Section 7 (Endless ninjas stop when both spire peekers fall; gate unlocks Bridge 7).
    level.connect("all_players_inside", AREAS + "Building7Landing", EVENTS + "CloseBridge6")
    for corner in CORNERS:
        level.connect("all_players_inside", AREAS + "B7SpiresApproach", EVENTS + f"FocusB7Spires{corner}")
    level.connect("enemies_defeated", GROUPS + "B7Peekers", EVENTS + "StopB7Ninjas")
    level.connect("enemies_defeated", GROUPS + "B7Peekers", EVENTS + "UnfocusCamera")
    level.connect("enemies_defeated", GROUPS + "B7Peekers", EVENTS + "B7ClearedGate")
    level.connect("enemies_defeated", GROUPS + "B7EndlessNinjas", EVENTS + "B7ClearedGate")

    # Section 8 (Timed 45 s Survival Holdout)
    level.connect("all_players_inside", AREAS + "Building8Landing", EVENTS + "CloseBridge7")
    level.connect("enemies_defeated", GROUPS + "Building8Holdout", "CheckpointManager/Checkpoint9", "_trigger_checkpoint")
    level.connect("enemies_defeated", GROUPS + "Building8Holdout", EVENTS + "OpenBridge8")

    # Section 9 (Shuriken Master's Crown -> Extraction Helipad -> Level Finished)
    level.connect("all_players_inside", AREAS + "Building9Landing", EVENTS + "CloseBridge8")
    level.connect("enemies_defeated", GROUPS + "Building9", "CheckpointManager/Checkpoint10", "_trigger_checkpoint")
    level.connect("enemies_defeated", GROUPS + "Building9", EVENTS + "OpenBridge9")
    level.connect("all_players_inside", "Level/EndLevelArea", EVENTS + "LevelFinished")

    level.write(sys.argv[1:])


if __name__ == "__main__":
    main()
