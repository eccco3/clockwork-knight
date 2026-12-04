class_name BuildMenu
extends CanvasLayer
## The build menu, which the Player makes. While the knight stands within NEAR of a build site that has something
## to build, a prompt names the site and says F builds there; F (the `use` action) opens a list of what can be
## built there, a number key builds that one, and F again, or walking off, closes it. Each site offers only what
## fits it: a lumber node a lumberyard, a metal node a mine, a tower site any tower.
##
## Each offer shows what it costs (Stock.PRICES), the scene's Stock, made once there are build sites, paying. One
## she cannot afford shows its cost in Hud.SHORT; picking it builds nothing and keeps the list open, saying what she
## lacks, while the Hud's count of it flashes.
##
## Of several sites near, she builds at the one she faces: the one she need turn least from straight ahead to face
## its edge, not at all while she stands on it, and of two alike the nearer, each metre farther counting as FARTHER
## radians. One alone near is hers whichever way she faces. She keeps to the site she has until another lies KEEP
## radians nearer her facing, and while the list is open it stays that site's.
##
## A build site is any Node3D in the group SITES with `radius`, the metres it spans from its middle, builds(), a
## list of {id, title, about}, build(id), and `title`, what it is called, by default its name: every ResourceNode
## (scripts/resource_node.gd) and TowerSite (scripts/tower_site.gd) is.
##
## Things she uses at once with F stand among the sites in the group USES, as a camp's Chest (scripts/chest.gd) does:
## each with `radius` and `title` as a site has them, `verb`, what she does to it, usable(), whether she may now, and
## use(). The prompt names it and its verb, and F uses it.

const SITES := &"build_sites"
const USES := &"uses"
const NEAR := 2.5  ## metres beyond a site's radius she may build from
const KEEP := 0.2
const FARTHER := 0.05
const INK := Color(1.0, 0.93, 0.82)
const FAINT := Color(0.86, 0.8, 0.7)
const LIFT := 150.0  ## pixels above the bottom of the screen that the menu and the prompt stand

var _hero: Player
var _stock: Stock
var _site: Node3D
var _offers: Array[Dictionary] = []
var _prompt := Label.new()
var _panel := PanelContainer.new()
var _list := VBoxContainer.new()


func _init(hero: Player) -> void:
	name = "BuildMenu"
	layer = 10
	_hero = hero


func _ready() -> void:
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
	if _stock == null and get_tree().has_group(SITES):
		_stock = Stock.of(_hero)
		_stock.changed.connect(func(_kind: StringName, _count: int) -> void:
			if _panel.visible:
				_open())
	if not (_panel.visible and _gap(_site) < NEAR):
		var faced := _faced()
		if faced != _site:
			_site = faced
			_close()
	_prompt.visible = _site != null and not _panel.visible
	if _prompt.visible:
		var verb: Variant = _site.get(&"verb") if _site.is_in_group(USES) else "build at"
		_prompt.text = "F  %s the %s" % [verb, _title(_site).to_lower()]
		_prompt.reset_size()
		_stand(_prompt)


## What `site` is called, or by default its node's name.
static func _title(site: Node3D) -> String:
	var title: Variant = site.get(&"title")
	return String(title) if title is String else String(site.name).capitalize()


## Whether `site` has something for her now: something to build, or, a thing she uses, its use.
static func _offering(site: Node3D) -> bool:
	return site.call(&"usable") if site.is_in_group(USES) else not site.call(&"builds").is_empty()


## Stands shown in the middle of the screen, LIFT above its foot.
func _stand(shown: Control) -> void:
	var view := get_viewport().get_visible_rect().size
	shown.position = Vector2((view.x - shown.size.x) * 0.5, view.y - LIFT - shown.size.y)


## How far she stands outside the edge of `site`, less than none on it.
func _gap(site: Node3D) -> float:
	if not is_instance_valid(site):
		return INF
	var off := site.global_position - _hero.global_position
	return Vector2(off.x, off.z).length() - float(site.get(&"radius"))


## The site she faces, of those near that have something for her, if any.
func _faced() -> Node3D:
	var ahead := Vector3(sin(_hero.facing), 0.0, cos(_hero.facing))
	var best: Node3D = null
	var least := INF
	var tree := _hero.get_tree()
	for site: Node3D in tree.get_nodes_in_group(SITES) + tree.get_nodes_in_group(USES):
		var gap := _gap(site)
		if gap >= NEAR or not _offering(site):
			continue
		var off := site.global_position - _hero.global_position
		off.y = 0.0
		var turn := 0.0
		if gap > 0.0:
			turn = maxf(ahead.angle_to(off) - asin(float(site.get(&"radius")) / off.length()), 0.0)
		var score := turn + maxf(gap, 0.0) * FARTHER - (KEEP if site == _site else 0.0)
		if score < least:
			least = score
			best = site
	return best


func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed(&"use", false, true):
		if _panel.visible:
			_close()
		elif _site and _site.is_in_group(USES) and _offering(_site):
			_site.call(&"use")
		elif _site and _offering(_site):
			_open()
		else:
			return
		get_viewport().set_input_as_handled()
	elif _panel.visible and e is InputEventKey and e.pressed and not e.echo:
		var pick: int = (e as InputEventKey).physical_keycode - KEY_1
		if pick >= 0 and pick < _offers.size():
			_pick(_offers[pick][&"id"])
			get_viewport().set_input_as_handled()


## Builds `id` at her site if she can afford it, paying for it, else leaves the list open saying what she lacks.
func _pick(id: StringName) -> void:
	if not _stock.spend(id):
		var lacking := _stock.lacks(id)
		_open("Not enough %s: %d of %d" % [lacking, _stock.count(lacking), Stock.PRICES[id][lacking]])
		return
	_site.call(&"build", id)
	_close()


## Opens the list at her site, ending with `note` if there is one.
func _open(note := "") -> void:
	for old in _list.get_children():
		old.free()
	_offers.assign(_site.call(&"builds"))
	var title := Label.new()
	title.text = _title(_site)
	_style(title, 17, INK)
	_list.add_child(title)
	for k in _offers.size():
		var id: StringName = _offers[k][&"id"]
		var offer := HBoxContainer.new()
		offer.add_theme_constant_override("separation", 24)
		offer.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var named := Label.new()
		named.text = "%d   %s" % [k + 1, _offers[k][&"title"]]
		named.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_style(named, 15, INK)
		offer.add_child(named)
		var cost := Label.new()
		cost.text = Stock.price_text(id)
		_style(cost, 15, INK if _stock.lacks(id) == &"" else Hud.SHORT)
		offer.add_child(cost)
		_list.add_child(offer)
		var about := Label.new()
		about.text = "      " + String(_offers[k][&"about"])
		_style(about, 13, FAINT)
		_list.add_child(about)
	if note:
		var said := Label.new()
		said.text = note
		_style(said, 13, Hud.SHORT)
		_list.add_child(said)
	var close := Label.new()
	close.text = "F  close"
	_style(close, 13, FAINT)
	_list.add_child(close)
	_panel.reset_size()
	_stand(_panel)
	_panel.visible = true


func _close() -> void:
	_panel.visible = false
