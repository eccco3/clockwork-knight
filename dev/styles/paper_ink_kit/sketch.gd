extends Harness
## Photographs one take of a style from the stage's views, into dev/shots/styles/<style>/<take>_<view>.png:
##
##   python -I dev/quiet.py --path . res://dev/styles/paper_ink_kit/sketch.tscn --resolution 1920x1080 --
##       take=engraving/copperplate [views=wide,knight]

func _ready() -> void:
	var which: String = args.get("take", "engraving/copperplate")
	var script := load("res://dev/styles/%s.gd" % which) as GDScript
	if script == null or not script.can_instantiate():
		get_tree().quit(1)
		return
	var take: Node3D = script.new()
	add_child(take)
	get_viewport().msaa_3d = Viewport.MSAA_4X
	var cam := add_camera(40.0)
	cam.far = 900.0
	cam.make_current()
	var dir := ProjectSettings.globalize_path("res://dev/shots/styles/" + which.get_base_dir())
	DirAccess.make_dir_recursive_absolute(dir)
	var views: Dictionary = take.views()
	var wanted: PackedStringArray = args.get("views", ",".join(views.keys())).split(",")
	for view: String in wanted:
		cam.look_at_from_position(views[view][0], views[view][1])
		cam.fov = views[view][2]
		take.frame(cam, view)
		for i in 10:
			await get_tree().process_frame
		save(await grab(), "%s/%s_%s.png" % [dir, which.get_file(), view])
	print("triangles: ", take.triangles)
	get_tree().quit()
