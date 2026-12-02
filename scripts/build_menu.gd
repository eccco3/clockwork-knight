class_name BuildMenu
extends CanvasLayer
## The build menu, which the Player makes. While the knight stands within NEAR of a build site that has something
## to build, a prompt says B builds; B (the `build` action) opens a list of what can be built there, a number key
## builds that one, and B again, or walking off, closes it.
##
## A build site is any Node3D in the group SITES with `radius`, the metres it spans from its middle, builds(), a
## list of {id, title, about}, and build(id). scripts/lumber_node.gd is one, offering a lumberyard.

const SITES := &"build_sites"
const NEAR := 2.5  ## metres beyond a site's radius she may build from
const INK := Color(1.0, 0.93, 0.82)
const FAINT := Color(0.86, 0.8, 0.7)
const LIFT := 150.0  ## pixels above the bottom of the screen that the menu and the prompt stand

var _hero: Node3D
var _site: Node3D
var _offers: Array[Dictionary] = []
var _prompt := Label.new()
var _panel := PanelContainer.new()
var _list := VBoxContainer.new()


func _init(hero: Node3D) -> void:
	name = "BuildMenu"
	layer = 10
	_hero = hero


func _ready() -> void:
	_prompt.text = "B  build"
	_style(_prompt, 15, INK)
	_prompt.visible = false
	add_child(_prompt)
	var frame := StyleBoxFlat.new()
	frame.bg_color = Hud.BACK
	frame.border_color = Hud.RIM
	frame.set_border_width_all(1)
	frame.set_content_margin_all(12.0)
	_panel.add_theme_stylebox_override("panel", frame)
	_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.visible = false
	_list.add_theme_constant_override("separation", 6)
	_panel.add_child(_list)
	add_child(_panel)


func _style(label: Label, size: int, colour: Color) -> void:
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", colour)
	label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	label.add_theme_constant_override("shadow_offset_x", 1)
	label.add_theme_constant_override("shadow_offset_y", 1)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(_dt: float) -> void:
	var near := _nearest()
	if near != _site:
		_site = near
		_close()
	_prompt.visible = _site != null and not _panel.visible and not _site.call(&"builds").is_empty()
	if _prompt.visible:
		_prompt.reset_size()
		_stand(_prompt)


## Stands shown in the middle of the screen, LIFT above its foot.
func _stand(shown: Control) -> void:
	var view := get_viewport().get_visible_rect().size
	shown.position = Vector2((view.x - shown.size.x) * 0.5, view.y - LIFT - shown.size.y)


## The nearest site she may build at, if any.
func _nearest() -> Node3D:
	var best: Node3D = null
	var gap := INF
	for site: Node3D in _hero.get_tree().get_nodes_in_group(SITES):
		var off := site.global_position - _hero.global_position
		var d := Vector2(off.x, off.z).length() - float(site.get(&"radius"))
		if d < NEAR and d < gap:
			gap = d
			best = site
	return best


func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed(&"build", false, true):
		if _panel.visible:
			_close()
		elif _site and not _site.call(&"builds").is_empty():
			_open()
		else:
			return
		get_viewport().set_input_as_handled()
	elif _panel.visible and e is InputEventKey and e.pressed and not e.echo:
		var pick: int = (e as InputEventKey).physical_keycode - KEY_1
		if pick >= 0 and pick < _offers.size():
			_site.call(&"build", _offers[pick][&"id"])
			_close()
			get_viewport().set_input_as_handled()


func _open() -> void:
	for old in _list.get_children():
		old.free()
	_offers.assign(_site.call(&"builds"))
	var title := Label.new()
	title.text = "Build"
	_style(title, 17, INK)
	_list.add_child(title)
	for k in _offers.size():
		var offer := Label.new()
		offer.text = "%d   %s" % [k + 1, _offers[k][&"title"]]
		_style(offer, 15, INK)
		_list.add_child(offer)
		var about := Label.new()
		about.text = "      " + String(_offers[k][&"about"])
		_style(about, 13, FAINT)
		_list.add_child(about)
	var close := Label.new()
	close.text = "B  close"
	_style(close, 13, FAINT)
	_list.add_child(close)
	_panel.reset_size()
	_stand(_panel)
	_panel.visible = true


func _close() -> void:
	_panel.visible = false
