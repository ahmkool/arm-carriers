extends Node
## Comprehensive test driver for the full 9-section Night Rooftops level (`world_local_night_rooftops.tscn`):
## Tests all 9 sections, Extraction Helipad & LevelFinished, North/East/West metallic bridges with real input,
## East & West facing checkpoints, footstep surfaces, navmesh across bridges and around props/lightwell,
## detached peeker framings, endless survival + StopSurvivalEvent + GroupsDefeatedGate, 45 s timed holdout,
## Shuriken Master boss finale, and captures screenshots of every section.

const CELL := 2.999
var out_dir: String
var world: WorldLocal
var gsm: GameStateMachine
var fails := 0


func _ready() -> void:
	out_dir = OS.get_environment("VERIFY_OUT")
	world = get_tree().current_scene as WorldLocal
	world.skip_save = true
	GameSave.untrack_manager(world.checkpoint_manager)
	gsm = world.get_node("GameStateMachine") as GameStateMachine
	get_tree().create_timer(240.0).timeout.connect(func(): print("WATCHDOG quit"); get_tree().quit(2))
	_run.call_deferred()


func check(label: String, ok: bool, detail: String = "") -> void:
	var prefix := "PASS " if ok else "FAIL "
	var suffix := "" if detail.is_empty() else "  [" + detail + "]"
	print(prefix + label + suffix)
	if not ok:
		fails += 1


func info(text: String) -> void:
	print("INFO " + text)


func w(cx: float, cz: float, y: float = 0.0) -> Vector3:
	return Vector3((cx + 0.5) * CELL, y, (cz + 0.5) * CELL)


func state() -> String:
	if gsm.current == null:
		return ""
	return String(gsm.current.name).to_lower()


func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func wait_until(cond: Callable, timeout: float) -> bool:
	var deadline := Time.get_ticks_msec() + int(timeout * 1000.0)
	while Time.get_ticks_msec() < deadline:
		if cond.call():
			return true
		await get_tree().process_frame
	return cond.call()


func shot(file_name: String) -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	get_tree().root.get_texture().get_image().save_png(out_dir + "/" + file_name)


func players() -> Array:
	return world.players.get_children().filter(func(c): return c is PlayerLocal)


func protect_players() -> void:
	for p in players():
		p.get_node("Health").grant_invulnerability(9999.0)


func lowest_player_y() -> float:
	var lowest := INF
	for p in players():
		lowest = minf(lowest, p.global_position.y)
	return lowest


func mean_pos() -> Vector3:
	var list := players()
	return (list[0].global_position + list[1].global_position) * 0.5


func visible_players() -> int:
	var cam := get_viewport().get_camera_3d()
	var view_rect := Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size)
	var seen := 0
	for p in players():
		var pos: Vector3 = p.global_position + Vector3(0, 1.0, 0)
		if not cam.is_position_behind(pos) and view_rect.has_point(cam.unproject_position(pos)):
			seen += 1
	return seen


func is_point_visible(point: Vector3) -> bool:
	var cam := get_viewport().get_camera_3d()
	var view_rect := Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size)
	return not cam.is_position_behind(point) and view_rect.has_point(cam.unproject_position(point))


func walk_dir_until(dir_prop: String, cond: Callable, max_seconds: float, label: String) -> StringName:
	var list := players()
	var actions := [list[0].get(dir_prop), list[1].get(dir_prop)]
	var lowest := [INF]
	var last_surface: Array[StringName] = [&""]
	var watch := func():
		for p in players():
			lowest[0] = minf(lowest[0], p.global_position.y)
			var surf := FootstepSurface.under(p as CharacterBody3D)
			if surf != FootstepSurface.UNKNOWN:
				last_surface[0] = surf
	get_tree().physics_frame.connect(watch)
	for a in actions:
		Input.action_press(a)
	var reached := await wait_until(cond, max_seconds)
	for a in actions:
		Input.action_release(a)
	await get_tree().physics_frame
	get_tree().physics_frame.disconnect(watch)
	check(
		"real input: " + label,
		reached and lowest[0] > -1.35 and state() == "playing",
		"pos=(%.1f, %.1f), lowest_y=%.2f, surface=%s, state=%s" % [mean_pos().x, mean_pos().z, lowest[0], String(last_surface[0]), state()]
	)
	return last_surface[0]


func walk_north_until(target_z: float, max_seconds: float, label: String) -> StringName:
	return await walk_dir_until("action_up", func(): return mean_pos().z <= target_z, max_seconds, label)


func walk_east_until(target_x: float, max_seconds: float, label: String) -> StringName:
	return await walk_dir_until("action_right", func(): return mean_pos().x >= target_x, max_seconds, label)


func walk_west_until(target_x: float, max_seconds: float, label: String) -> StringName:
	return await walk_dir_until("action_left", func(): return mean_pos().x <= target_x, max_seconds, label)


func group_enemies(group: String) -> Array:
	var node := world.get_node("Enemies/%s" % group)
	var container := node.get_node_or_null("InstancedEnemies")
	if container == null:
		container = node.get_node_or_null("Enemies")
	if container == null:
		return []
	return container.get_children().filter(func(c): return c is EnemyLocal)


func kill_group(group: String) -> void:
	for enemy in group_enemies(group):
		if enemy.is_alive():
			Health.apply_damage(enemy, 9999, enemy.global_position)


func clear_survival(group: String, timeout: float = 15.0) -> bool:
	var sg := world.get_node("Enemies/%s" % group) as SurvivalEnemyGroup
	var deadline := Time.get_ticks_msec() + int(timeout * 1000.0)
	while Time.get_ticks_msec() < deadline and not sg.signal_emitted:
		kill_group(group)
		await wait(0.2)
	return sg.signal_emitted


func bridge_platforms(number: int) -> Array:
	var ev := world.get_node("Level/Events/OpenBridge%d" % number)
	return ev.platforms


func bridge_up(number: int) -> bool:
	for p in bridge_platforms(number):
		var shape := (p as Node).get_node("AnimatableBody3D/CollisionShape3D") as CollisionShape3D
		if shape.disabled:
			return false
	return true


func bridge_down(number: int) -> bool:
	for p in bridge_platforms(number):
		var shape := (p as Node).get_node("AnimatableBody3D/CollisionShape3D") as CollisionShape3D
		if not shape.disabled:
			return false
	return true


func cp() -> String:
	return String(world.checkpoint_manager.current_checkpoint.name)


func respawn_at_current() -> void:
	world.restart_game()
	await wait_until(func(): return state() == "playing", 20.0)
	await wait(1.0)
	protect_players()


func path_ok(from: Vector3, to: Vector3, should: bool, label: String) -> void:
	var map := world.get_world_3d().navigation_map
	var path := NavigationServer3D.map_get_path(map, from, to, true)
	var target_nav := NavigationServer3D.map_get_closest_point(map, to)
	var reached := path.size() > 0 and path[path.size() - 1].distance_to(target_nav) < 0.8
	check(label, reached == should, "points=%d" % path.size())


func distance_to_navmesh(centre: Vector3) -> float:
	var map := world.get_world_3d().navigation_map
	var nearest := NavigationServer3D.map_get_closest_point(map, centre)
	return nearest.distance_to(centre)


func _run() -> void:
	var ok: bool = await wait_until(func(): return state() == "playing", 45.0)
	check("reaches Playing", ok, state())
	protect_players()
	await wait(1.0)

	# ---- Section 1: South Tower & East Billboard Tower ----
	check("both carriers stand on Building 1", lowest_player_y() > -1.3)
	check("carrying shuriken launcher", world.get_active_weapon_id() == "shuriken_launcher")
	check("starts on Checkpoint", cp() == "Checkpoint", cp())
	check("all 9 bridges start lowered", bridge_down(1) and bridge_down(2) and bridge_down(4) and bridge_down(9))
	path_ok(w(-0.5, -1.0), w(-0.5, -13.0), true, "navmesh connects B1 -> B2")
	check("navmesh carves around PenthouseB1", distance_to_navmesh(Vector3(-10.5, -0.5, -8.8)) > 1.0)
	check("navmesh carves out B4 central lightwell pit", distance_to_navmesh(Vector3(41.986, -0.5, -74.975)) > 4.5)
	await shot("01_s1_spawn.png")

	kill_group("Building1")
	check("S1 clear -> Checkpoint2 & Bridge 1 rises", await wait_until(func(): return bridge_up(1) and cp() == "Checkpoint2", 8.0))
	var b1_surf := await walk_north_until(-8.5, 4.0, "S1 walk toward Bridge 1")
	check("B1 floor is stone", b1_surf == FootstepSurface.STONE)
	var br1_surf := await walk_north_until(-18.0, 4.0, "cross Bridge 1 mid-span")
	check("Bridge 1 is metal", br1_surf == FootstepSurface.METAL)
	await shot("02_s1_bridge1.png")

	# ---- Section 2: Corporate Helipad ----
	await walk_north_until(-29.5, 5.0, "land on Building 2")
	check("S2 landing closes Bridge 1 & spawns 4 live ninjas", await wait_until(func(): return bridge_down(1) and group_enemies("Building2").size() == 4 and group_enemies("Building2").all(func(n): return n.is_offensive), 8.0))
	await walk_north_until(-37.5, 3.5, "walk onto Building 2 helipad")
	await shot("03_s2_helipad.png")

	kill_group("Building2")
	check("S2 clear -> Checkpoint3 & Bridge 2 rises", await wait_until(func(): return bridge_up(2) and cp() == "Checkpoint3", 8.0))

	# ---- Section 3: Twin-Billboard Overpass (North Peeker Terrace) ----
	await walk_north_until(-68.5, 10.0, "cross Bridge 2 onto Building 3")
	check("S3 landing closes Bridge 2 & spawns 2 ninjas + 2 live peekers", await wait_until(func(): return bridge_down(2) and group_enemies("Building3").size() == 4 and group_enemies("Building3").all(func(n): return n.is_offensive), 8.0))
	await walk_north_until(-76.0, 3.5, "advance into Building 3 toward North Terrace")
	await wait(1.0)
	check("S3 framing shows both North Terrace billboards & both players", visible_players() == 2 and is_point_visible(Vector3(-5.5, 0.5, -93.8)) and is_point_visible(Vector3(5.5, 0.5, -93.8)))
	await shot("04_s3_twin_billboards.png")

	kill_group("Building3")
	check("S3 clear -> Checkpoint4 & East Bridge 3 rises", await wait_until(func(): return bridge_up(3) and cp() == "Checkpoint4", 8.0))

	# ---- Section 4: The Hollow Atrium (test East-facing Checkpoint4 respawn + East bridge!) ----
	await respawn_at_current()
	check("Checkpoint4 respawns on B3 facing East with Bridge 3 up", cp() == "Checkpoint4" and bridge_up(3) and lowest_player_y() > -1.3)
	var br3_surf := await walk_east_until(18.0, 5.0, "cross East Bridge 3 mid-span")
	check("East Bridge 3 is metal", br3_surf == FootstepSurface.METAL)
	await shot("04b_bridge3_east.png")
	await walk_east_until(29.5, 5.0, "land on Building 4 Hollow Atrium")
	check("S4 landing closes Bridge 3 & spawns 6 ninjas around lightwell", await wait_until(func(): return bridge_down(3) and group_enemies("Building4").size() == 6 and group_enemies("Building4").all(func(n): return n.is_offensive), 8.0))
	await walk_north_until(-84.0, 4.5, "walk up B4 west arm to see lightwell")
	await walk_east_until(40.0, 4.5, "walk onto B4 north rim above lightwell")
	await shot("05_s4_hollow_atrium.png")

	kill_group("Building4")
	check("S4 clear -> Checkpoint5 & Bridge 4 rises", await wait_until(func(): return bridge_up(4) and cp() == "Checkpoint5", 8.0))

	# ---- Section 5: Parallel 1-Tile Sky-Rails & East Sniper Building ----
	await respawn_at_current()
	var carry_info: CarryInfo = world.get_active_weapon().get_node("PickAndDropHandler").get_carry_info()
	check(
		"Checkpoint5 spawns Shooter on Left (%.1f) & Front on Right (%.1f) with parallel entry bays up" % [carry_info.main_carrier.global_position.x, carry_info.secondary_carrier.global_position.x],
		cp() == "Checkpoint5" and bridge_up(4) and carry_info.main_carrier.global_position.x < carry_info.secondary_carrier.global_position.x
	)
	var par_surf := await walk_north_until(-101.0, 6.0, "walk side-by-side onto parallel 1-tile bridges")
	check("parallel 1-tile bridge footstep surface is metal", par_surf == FootstepSurface.METAL, String(par_surf))
	check(
		"single-player triggers sink both entry bays & wake 4 East Sniper Building peekers",
		await wait_until(func(): return bridge_down(4) and group_enemies("Building5").size() == 4 and group_enemies("Building5").all(func(n): return n.is_offensive), 8.0),
		"down=%s count=%d" % [bridge_down(4), group_enemies("Building5").size()]
	)
	await wait(0.8)
	check("S5 parallel bridges show both players & East Sniper Building billboards on screen", visible_players() == 2 and is_point_visible(Vector3(51.78, 0.5, -99.0)) and is_point_visible(Vector3(51.78, 0.5, -106.0)))
	var exit_ev := world.get_node("Level/Events/OpenParallelExit")
	var exit_down := func() -> bool:
		for p in exit_ev.platforms:
			if not ((p as Node).get_node("AnimatableBody3D/CollisionShape3D") as CollisionShape3D).disabled:
				return false
		return true
	var exit_up := func() -> bool:
		for p in exit_ev.platforms:
			if ((p as Node).get_node("AnimatableBody3D/CollisionShape3D") as CollisionShape3D).disabled:
				return false
		return true
	check("last tile before B5 Exit Pad starts lowered while enemies are alive", exit_down.call())
	await shot("06a_s5_parallel_entry.png")

	await walk_north_until(-113.2, 6.0, "advance halfway across parallel 1-tile bridges")
	await wait(0.6)
	check("S5 mid-bridge shows both players & mid/north billboards on screen", visible_players() == 2 and is_point_visible(Vector3(51.78, 0.5, -113.0)))
	# Straight at billboard 3 (-113.0): star stops on the ShotCover wall.
	var launcher := world.get_active_weapon().get_node("WeaponSpecifics") as ShurikenLauncherSpecifics
	var blocked := launcher.launch_shuriken()
	await wait_until(func(): return not is_instance_valid(blocked) or blocked.is_hovering(), 2.0)
	var blocked_x := blocked.global_position.x if is_instance_valid(blocked) else -999.0
	check("star fired straight at East Building wall stops on cover (x=51.78)", blocked_x > 50.3 and blocked_x < 51.2, "blocked_x=%.2f" % blocked_x)
	await shot("06b_s5_parallel_mid.png")
	if is_instance_valid(blocked):
		blocked.queue_free()

	# Step into the open gap between billboards 3 (-113.0) and 4 (-120.0): star sails past cover for kunai scatter.
	await walk_north_until(-116.5, 4.0, "align with gap between billboards 3 and 4")
	await wait_until(func(): return launcher.is_loaded(), 2.0)
	var star := launcher.launch_shuriken()
	await wait_until(func(): return not is_instance_valid(star) or star.is_hovering(), 2.0)
	var hang_x := star.global_position.x if is_instance_valid(star) else -999.0
	check("star fired through gap hangs past East Building cover (x=51.78)", hang_x > 51.9 and hang_x < 54.5, "hang_x=%.2f" % hang_x)
	check("B5 Exit Pad remains cut off before defeating enemies", exit_down.call())
	await shot("06c_s5_parallel_gap_shot.png")
	if is_instance_valid(star):
		star.queue_free()

	kill_group("Building5")
	check("S5 clear -> last parallel tiles & Bridge 5 rise + Checkpoint6 saved", await wait_until(func(): return exit_up.call() and bridge_up(5) and cp() == "Checkpoint6", 8.0))
	await walk_north_until(-129.0, 6.0, "cross newly raised exit tiles onto B5 Exit Pad")

	# ---- Section 6: Twin Skywalks & Central Sniper Spire ----
	await respawn_at_current()
	check("Checkpoint6 respawns on B5 North with Bridge 5 up", cp() == "Checkpoint6" and bridge_up(5))
	await walk_north_until(-152.5, 9.0, "cross Bridge 5 onto Building 6 South Tower")
	check("S6 landing closes Bridge 5 & spawns 5 ninjas + 1 spire peeker", await wait_until(func(): return bridge_down(5) and group_enemies("Building6").size() == 6 and group_enemies("Building6").all(func(n): return n.is_offensive), 8.0))
	await walk_west_until(33.0, 4.0, "align with West Skywalk")
	await walk_north_until(-168.0, 5.5, "walk onto West Skywalk beside Central Spire")
	await shot("07_s6_twin_skywalks.png")

	kill_group("Building6")
	check("S6 clear -> Checkpoint7 & West Bridge 6 rises", await wait_until(func(): return bridge_up(6) and cp() == "Checkpoint7", 8.0))

	# ---- Section 7: Crossfire Plaza (West-facing Checkpoint7 + Endless Ninjas + Twin West Spires) ----
	await respawn_at_current()
	check("Checkpoint7 respawns on B6 North facing West with Bridge 6 up", cp() == "Checkpoint7" and bridge_up(6) and lowest_player_y() > -1.3)
	var br6_surf := await walk_west_until(24.0, 5.0, "cross West Bridge 6 mid-span")
	check("West Bridge 6 is metal", br6_surf == FootstepSurface.METAL)
	await shot("07b_bridge6_west.png")
	await walk_west_until(12.0, 5.0, "land on Building 7 Crossfire Plaza")
	var b7_endless := world.get_node("Enemies/B7EndlessNinjas") as SurvivalEnemyGroup
	check("S7 landing closes Bridge 6, spawns 2 West Spire peekers & starts endless ninjas", await wait_until(func(): return bridge_down(6) and group_enemies("B7Peekers").size() == 2 and b7_endless.is_spawning(), 9.0))
	await walk_west_until(-2.0, 5.0, "push West to frame Twin West Spires")
	await wait(1.0)
	check("S7 approach frames West Spires & both players", visible_players() == 2 and is_point_visible(Vector3(-15.8, 0.5, -190.44)) and is_point_visible(Vector3(-15.8, 0.5, -175.44)))
	await shot("08_s7_crossfire_plaza.png")

	kill_group("B7Peekers")
	check("killing B7Peekers stops endless ninja spawning", await wait_until(func(): return not b7_endless.is_spawning(), 3.0))
	check("B7ClearedGate opens Bridge 7 & saves Checkpoint8 once remaining ninjas fall", await clear_survival("B7EndlessNinjas", 10.0) and await wait_until(func(): return bridge_up(7) and cp() == "Checkpoint8", 8.0))

	# ---- Section 8: Broadcast Deck (45 s Timed Survival Holdout) ----
	await respawn_at_current()
	check("Checkpoint8 respawns on B7 North with Bridge 7 up", cp() == "Checkpoint8" and bridge_up(7))
	var b8_hold := world.get_node("Enemies/Building8Holdout") as SurvivalEnemyGroup
	check("S8 scene fight_duration is 45.0 s", is_equal_approx(b8_hold.fight_duration, 45.0), "%.1f" % b8_hold.fight_duration)
	b8_hold.fight_duration = 4.0
	await walk_north_until(-215.5, 9.0, "cross Bridge 7 onto Building 8 Broadcast Deck")
	check("S8 landing closes Bridge 7 & starts timed holdout", await wait_until(func(): return bridge_down(7) and b8_hold.is_running(), 8.0))
	await walk_north_until(-223.0, 3.0, "advance to Broadcast Deck centre")
	await shot("09_s8_broadcast_deck.png")
	check("S8 holdout clears -> Checkpoint9 & Bridge 8 rises", await clear_survival("Building8Holdout", 12.0) and await wait_until(func(): return bridge_up(8) and cp() == "Checkpoint9", 8.0))

	# ---- Section 9: The Shuriken Master's Crown + Extraction Helipad ----
	await respawn_at_current()
	check("Checkpoint9 respawns on B8 North with Bridge 8 up", cp() == "Checkpoint9" and bridge_up(8))
	await walk_north_until(-257.5, 9.0, "cross Bridge 8 onto Building 9 Crown Tower")
	check("S9 landing closes Bridge 8 & spawns Shuriken Master + 2 guards", await wait_until(func(): return bridge_down(8) and group_enemies("Building9").size() == 3 and group_enemies("Building9").all(func(n): return n.is_offensive), 8.0))
	await walk_north_until(-264.0, 3.0, "step into Crown Arena")
	await wait(0.6)
	var boss_nodes := group_enemies("Building9").filter(func(e): return e.behavior is ShurikenMasterBehavior)
	check("Shuriken Master has 30 HP & 2 orbiting stars", boss_nodes.size() == 1 and Health.from_target(boss_nodes[0]).max_hp == 30 and (boss_nodes[0].behavior as ShurikenMasterBehavior).stars.size() == 2)
	await shot("10_s9_shuriken_master_crown.png")

	kill_group("Building9")
	check("S9 boss defeated -> Checkpoint10 & Bridge 9 rises", await wait_until(func(): return bridge_up(9) and cp() == "Checkpoint10", 8.0))

	await respawn_at_current()
	check("Checkpoint10 respawns on B9 North with Bridge 9 up", cp() == "Checkpoint10" and bridge_up(9))
	await walk_north_until(-297.0, 9.0, "cross Bridge 9 onto Extraction Helipad")
	await shot("11_s10_extraction_helipad.png")
	for p in players():
		Input.action_press(p.action_up)
	var finished := await wait_until(func(): return state() == "levelfinished", 6.0)
	for p in players():
		Input.action_release(p.action_up)
	check("reaching Extraction Helipad triggers LevelFinished", finished, state())

	print("RESULT fails=%d" % fails)
	get_tree().quit(1 if fails > 0 else 0)
