extends Harness
## Lays a style's shots out as one captioned contact sheet, a row to a take under its TITLE, IDEA and BUILD,
## wrapped to the sheet's width, into dev/shots/styles/<style>/sheet.png:
##
##   python -I dev/quiet.py --path . res://dev/styles/cel/sheet.tscn -- style=cel takes=pulp

const VIEWS: Array[String] = ["wide", "grinner", "knight", "towers", "blast"]
const THUMB := Vector2i(768, 432)
const PAD := 12
const GAP := 10


func _ready() -> void:
	var style: String = args.get("style", "cel")
	var takes: PackedStringArray = args.get("takes", "").split(",")
	var dir := ProjectSettings.globalize_path("res://dev/shots/styles/" + style)
	var width := PAD + VIEWS.size() * (THUMB.x + PAD)
	var sheet := SubViewport.new()
	sheet.disable_3d = true
	sheet.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(sheet)
	var back := ColorRect.new()
	back.color = Color("1b1b1e")
	sheet.add_child(back)
	var y := PAD
	for row in takes.size():
		var words: Dictionary = (load("res://dev/styles/%s/%s.gd" % [style, takes[row]]) as GDScript).get_script_constant_map()
		var lines := [["%s, take %d: %s" % [style, row + 1, words.get("TITLE", takes[row])], 32, Color.WHITE],
			[words.get("IDEA", ""), 23, Color("e4e4e8")], [words.get("BUILD", ""), 21, Color("a9a9b2")]]
		for line in lines:
			var text := Label.new()
			text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			text.add_theme_font_size_override("font_size", line[1])
			text.add_theme_color_override("font_color", line[2])
			text.text = line[0]
			sheet.add_child(text)
			text.position = Vector2(PAD, y)
			text.size = Vector2(width - PAD * 2, 0)
			y += int(text.get_theme_font("font").get_multiline_string_size(line[0], HORIZONTAL_ALIGNMENT_LEFT,
				width - PAD * 2, line[1]).y) + GAP
		for col in VIEWS.size():
			var shot := Image.load_from_file("%s/%s_%s.png" % [dir, takes[row], VIEWS[col]])
			if shot == null:
				continue
			shot.resize(THUMB.x, THUMB.y, Image.INTERPOLATE_LANCZOS)
			var thumb := TextureRect.new()
			thumb.texture = ImageTexture.create_from_image(shot)
			thumb.position = Vector2(PAD + col * (THUMB.x + PAD), y)
			sheet.add_child(thumb)
		y += THUMB.y + PAD
	sheet.size = Vector2i(width, y)
	back.size = sheet.size
	for i in 4:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	save(sheet.get_texture().get_image(), dir + "/sheet.png", "sheet")
	get_tree().quit()
