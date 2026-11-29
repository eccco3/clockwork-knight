extends Harness
## Lays a style's shots out as one contact sheet, a row to a take, into dev/shots/styles/<style>/sheet.png:
##
##   python -I dev/quiet.py --path . res://dev/styles/paper_ink_kit/sheet.tscn -- style=engraving
##       takes=copperplate,woodcut,chiaroscuro

const VIEWS: Array[String] = ["wide", "grinner", "knight", "towers", "blast"]
const THUMB := Vector2i(768, 432)
const PAD := 12
const LABEL := 46


func _ready() -> void:
	var style: String = args.get("style", "engraving")
	var takes: PackedStringArray = args.get("takes", "").split(",")
	var dir := ProjectSettings.globalize_path("res://dev/shots/styles/" + style)
	var size := Vector2i(PAD + VIEWS.size() * (THUMB.x + PAD), PAD + takes.size() * (THUMB.y + LABEL + PAD))
	var sheet := SubViewport.new()
	sheet.size = size
	sheet.disable_3d = true
	sheet.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(sheet)
	var back := ColorRect.new()
	back.color = Color("1b1b1e")
	back.size = size
	sheet.add_child(back)
	for row in takes.size():
		var top := PAD + row * (THUMB.y + LABEL + PAD)
		var name := Label.new()
		name.text = "%s, take %d: %s" % [style, row + 1, takes[row]]
		name.position = Vector2(PAD, top + 2)
		name.add_theme_font_size_override("font_size", 30)
		sheet.add_child(name)
		for col in VIEWS.size():
			var shot := Image.load_from_file("%s/%s_%s.png" % [dir, takes[row], VIEWS[col]])
			if shot == null:
				continue
			shot.resize(THUMB.x, THUMB.y, Image.INTERPOLATE_LANCZOS)
			var thumb := TextureRect.new()
			thumb.texture = ImageTexture.create_from_image(shot)
			thumb.position = Vector2(PAD + col * (THUMB.x + PAD), top + LABEL)
			sheet.add_child(thumb)
	for i in 4:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	save(sheet.get_texture().get_image(), dir + "/sheet.png", "sheet")
	get_tree().quit()
