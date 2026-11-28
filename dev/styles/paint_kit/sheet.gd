extends Node
## Lays each style's sketches out as one contact sheet, <out>/<style>/sheet.png: a take to a row, its wide shot
## beside its close shots of a grinner, the knight and a blast, captioned with its idea and what building it takes.
##
##   python -I dev/quiet.py --path . res://dev/styles/paint_kit/sheet.tscn --resolution 320x180 -- [out=res://dev/shots/styles]

const Takes := preload("res://dev/styles/paint_kit/takes.gd")
const WIDE := Vector2i(1024, 576)
const CLOSE := Vector2i(448, 252)
const BAR := 178
const PAPER := Color(0.09, 0.09, 0.1)
const INK := Color(0.92, 0.9, 0.86)


func _ready() -> void:
	var out := "res://dev/shots/styles"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("out="):
			out = a.substr(4)
	var styles := {}
	for take: Dictionary in Takes.all():
		styles.get_or_add(take["style"], []).append(take)
	for style: String in styles:
		var takes: Array = styles[style]
		var folder := ProjectSettings.globalize_path("%s/%s" % [out, style])
		var row := WIDE.y + BAR
		var vp := SubViewport.new()
		vp.size = Vector2i(WIDE.x + CLOSE.x * 2, row * takes.size())
		vp.disable_3d = true
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		add_child(vp)
		var paper := ColorRect.new()
		paper.color = PAPER
		paper.size = vp.size
		vp.add_child(paper)
		for i in takes.size():
			var take: Dictionary = takes[i]
			var top := row * i
			_picture(vp, "%s/%s_wide.png" % [folder, take["id"]], Vector2(0, top + BAR), WIDE)
			var views := ["grinner", "knight", "blast"]
			for j in views.size():
				_picture(vp, "%s/%s_%s.png" % [folder, take["id"], views[j]],
					Vector2(WIDE.x + CLOSE.x * (j % 2), top + BAR + CLOSE.y * (j / 2)), CLOSE)
			_words(vp, "%s: %s" % [style.replace("_", " "), take["title"]], Vector2(16, top + 8), vp.size.x - 32, 34)
			_words(vp, take["idea"], Vector2(16, top + 54), vp.size.x - 32, 19)
			_words(vp, "To build: " + take["build"], Vector2(16, top + 122), vp.size.x - 32, 17, 0.7)
			_words(vp, "wide, then a grinner, the knight and a blast", Vector2(WIDE.x + CLOSE.x + 12, top + BAR + CLOSE.y + 12),
				CLOSE.x - 24, 16, 0.5)
		for f in 4:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var path := folder + "/sheet.png"
		print("sheet: ", path, " -> ", error_string(vp.get_texture().get_image().save_png(path)))
	get_tree().quit()


func _picture(vp: SubViewport, path: String, at: Vector2, size: Vector2i) -> void:
	var img := Image.load_from_file(path)
	if img == null:
		return
	img.resize(size.x, size.y, Image.INTERPOLATE_LANCZOS)
	var rect := TextureRect.new()
	rect.texture = ImageTexture.create_from_image(img)
	rect.position = at
	vp.add_child(rect)


func _words(vp: SubViewport, text: String, at: Vector2, wide: float, size: int, strength := 1.0) -> void:
	var label := Label.new()
	label.text = text
	label.position = at
	label.size = Vector2(wide, 10)
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", Color(INK, strength))
	vp.add_child(label)
