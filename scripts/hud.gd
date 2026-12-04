class_name Hud
extends CanvasLayer
## The knight's health and stamina: two bars at the top left, each as long as the most she can have, so they
## lengthen as she grows. What a blow takes shows pale for a moment before the health bar catches up. While both
## are full and nothing has changed for a few seconds, the bars fade away. Once the scene has a Stock, its lumber
## shows below them, by a sawn log's end, and its metal below that, by a lump of ore, once there has been any; each
## flashes SHORT for FLASH seconds when she has too little of it for a build.

const AT := Vector2(44, 38)
const PER_POINT := 3.0
const HEALTH_HIGH := 9.0
const STAMINA_HIGH := 5.0
const GAP := 7.0
const LINGER := 3.0
const LOSS_WAIT := 0.55
const LOSS_RATE := 60.0
const HEALTH_FILL := Color(0.6, 0.075, 0.06)
const HEALTH_LOSS := Color(0.93, 0.8, 0.62)
const STAMINA_FILL := Color(0.4, 0.58, 0.32)
const BACK := Color(0.02, 0.015, 0.01, 0.55)
const RIM := Color(0.78, 0.62, 0.32, 0.85)
const LUMBER_AT := Vector2(44, 70)
const ROW := 24.0  ## pixels from one kind's row to the next
const INK := Color(1.0, 0.93, 0.82)
const BARK := Color(0.48, 0.38, 0.30)
const SAWN := Color(0.86, 0.74, 0.55)
const RING := Color(0.62, 0.47, 0.31)
const ORE := Color(0.58, 0.60, 0.65)
const ORE_LIT := Color(0.80, 0.83, 0.88)
const ORE_TAN := Color(0.83, 0.69, 0.47)
const SHORT := Color(0.93, 0.42, 0.32)  ## what she cannot afford
const FLASH := 1.2

var _health: Health
var _stamina: Stamina
var _box := Control.new()
var _health_fill: ColorRect
var _health_loss: ColorRect
var _stamina_fill: ColorRect
var _loss := 0.0
var _loss_wait := 0.0
var _quiet := 0.0
var _seen := Vector2.ZERO
var _stock: Stock
var _rows := {}  ## each kind's icon and count
var _flash := {}  ## each kind's flash left


func _init(health: Health, stamina: Stamina) -> void:
	name = "Hud"
	layer = 10
	_health = health
	_stamina = stamina


func _ready() -> void:
	_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_box.modulate.a = 0.0
	add_child(_box)
	var health := _bar(0.0, HEALTH_HIGH, _health.most, [HEALTH_LOSS, HEALTH_FILL])
	_health_loss = health[0]
	_health_fill = health[1]
	_stamina_fill = _bar(HEALTH_HIGH + GAP, STAMINA_HIGH, _stamina.most, [STAMINA_FILL])[0]
	_loss = _health.left
	_seen = Vector2(_health.left, _stamina.left)
	_row(Stock.LUMBER, func(icon: Control) -> void:
		var c := Vector2(8, 8)
		icon.draw_circle(c, 8.0, BARK)
		icon.draw_circle(c, 6.4, SAWN)
		icon.draw_arc(c, 4.2, 0.0, TAU, 20, RING, 1.0, true)
		icon.draw_arc(c, 2.1, 0.0, TAU, 12, RING, 1.0, true))
	_row(Stock.METAL, func(icon: Control) -> void:
		var lump := PackedVector2Array([Vector2(1, 9), Vector2(4, 3), Vector2(10, 1), Vector2(15, 6), Vector2(14, 13),
			Vector2(7, 15)])
		icon.draw_colored_polygon(lump, ORE)
		icon.draw_colored_polygon(PackedVector2Array([Vector2(4, 3), Vector2(10, 1), Vector2(15, 6), Vector2(8, 7)]),
			ORE_LIT)
		icon.draw_colored_polygon(PackedVector2Array([Vector2(1, 9), Vector2(8, 7), Vector2(7, 15)]), ORE_TAN)
		lump.append(lump[0])
		icon.draw_polyline(lump, RING.darkened(0.4), 1.0, true))


## The row of the stock's `kind` below the last: its icon, drawn by `draw`, and its count.
func _row(kind: StringName, draw: Callable) -> void:
	var at := LUMBER_AT + Vector2(0.0, ROW * _rows.size())
	var icon := Control.new()
	icon.position = at
	icon.size = Vector2(16, 16)
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	icon.draw.connect(draw.bind(icon))
	var count := Label.new()
	count.position = at + Vector2(24, -3)
	count.add_theme_font_size_override("font_size", 15)
	count.add_theme_color_override("font_color", INK)
	count.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	count.add_theme_constant_override("shadow_offset_x", 1)
	count.add_theme_constant_override("shadow_offset_y", 1)
	count.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for shown: Control in [icon, count]:
		shown.visible = false
		add_child(shown)
	_rows[kind] = [icon, count]
	_flash[kind] = 0.0


func _bar(top: float, high: float, most: float, colours: Array[Color]) -> Array[ColorRect]:
	var style := StyleBoxFlat.new()
	style.bg_color = BACK
	style.border_color = RIM
	style.set_border_width_all(1)
	var frame := Panel.new()
	frame.add_theme_stylebox_override("panel", style)
	frame.position = AT + Vector2(-2.0, top - 2.0)
	frame.size = Vector2(most * PER_POINT + 4.0, high + 4.0)
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_box.add_child(frame)
	var fills: Array[ColorRect] = []
	for colour in colours:
		var fill := ColorRect.new()
		fill.color = colour
		fill.position = AT + Vector2(0.0, top)
		fill.size = Vector2(most * PER_POINT, high)
		fill.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_box.add_child(fill)
		fills.append(fill)
	return fills


func _process(dt: float) -> void:
	var now := Vector2(_health.left, _stamina.left)
	if now != _seen:
		if now.x < _seen.x:
			_loss_wait = LOSS_WAIT
		_seen = now
		_quiet = 0.0
	_quiet += dt
	_loss_wait -= dt
	if _loss_wait <= 0.0:
		_loss = move_toward(_loss, _health.left, LOSS_RATE * dt)
	_loss = maxf(_loss, _health.left)
	_health_fill.size.x = _health.left * PER_POINT
	_health_loss.size.x = _loss * PER_POINT
	_stamina_fill.size.x = _stamina.left * PER_POINT
	var rested := _health.left >= _health.most and _stamina.left >= _stamina.most and _quiet > LINGER
	_box.modulate.a = move_toward(_box.modulate.a, 0.0 if rested else 1.0, dt * (1.2 if rested else 5.0))
	if _stock == null:
		_stock = get_tree().get_first_node_in_group(Stock.GROUP) as Stock
		if _stock:
			_stock.short.connect(func(kind: StringName) -> void:
				if _flash.has(kind):
					_flash[kind] = FLASH)
	if not _stock:
		return
	for kind: StringName in _rows:
		var icon: Control = _rows[kind][0]
		var count: Label = _rows[kind][1]
		count.text = "%s  %d" % [String(kind).capitalize(), _stock.count(kind)]
		_flash[kind] = maxf(_flash[kind] - dt, 0.0)
		var beat := 0.5 + 0.5 * cos(float(_flash[kind]) / FLASH * 3.0 * TAU)
		count.add_theme_color_override("font_color", INK.lerp(SHORT, 1.0 - beat))
		var shows: bool = kind == Stock.LUMBER or icon.visible or _stock.count(kind) > 0 or _flash[kind] > 0.0
		icon.visible = shows
		count.visible = shows
