class_name Stock
extends Node
## The scene's store of what things are built with, lumber, which a lumberyard (scripts/lumberyard.gd) adds as its
## lumberjacks fell trees, and metal, which a mine (scripts/mine.gd) adds as its crane tips the ore its miners break
## into its bin. It starts with START. Every building costs what PRICES asks, by the id its build site offers it
## under; the build menu (scripts/build_menu.gd) spend()s it, and a build she cannot afford is refused, `short`
## telling the Hud which kind fell short. One to a scene, made when first wanted: of(). The Hud shows it once there
## is one.

signal changed(kind: StringName, count: int)
signal short(kind: StringName)

const GROUP := &"stock"
const LUMBER := &"lumber"
const METAL := &"metal"
## What each building costs, by its id: TowerSite.KINDS' towers, LumberNode's lumberyard, MetalNode's mine. A
## lumberyard yields about 5.6 lumber a minute, so after the first a tower takes two to three minutes' felling; a
## mine yields about 17 metal a minute, which nothing costs yet.
const PRICES := {
	&"lumberyard": {LUMBER: 10},
	&"mine": {LUMBER: 15},
	&"arrow": {LUMBER: 12},
	&"lobber": {LUMBER: 18},
}
## Enough for the first lumberyard and too little for any tower, so that she cannot spend her way out of ever
## affording one.
const START := {LUMBER: 10}

var _counts := START.duplicate()


func _init() -> void:
	name = "Stock"


## The scene's stock, made beside the topmost Node3D above `near` if it has none.
static func of(near: Node3D) -> Stock:
	return Shared.of(near, GROUP, func() -> Node: return Stock.new()) as Stock


## What building `id` costs, as "12 lumber"; "" if it is free.
static func price_text(id: StringName) -> String:
	var parts: PackedStringArray = []
	var price: Dictionary = PRICES.get(id, {})
	for kind: StringName in price:
		parts.append("%d %s" % [price[kind], kind])
	return ", ".join(parts)


func count(kind: StringName) -> int:
	return _counts.get(kind, 0)


func add(kind: StringName, much: int) -> void:
	_counts[kind] = count(kind) + much
	changed.emit(kind, _counts[kind])


## The first kind the stock holds too little of to build `id`, or &"" if it can afford it.
func lacks(id: StringName) -> StringName:
	var price: Dictionary = PRICES.get(id, {})
	for kind: StringName in price:
		if count(kind) < price[kind]:
			return kind
	return &""


## Takes what building `id` costs and says so, or, if it cannot afford it, takes nothing, emits `short` and says
## not.
func spend(id: StringName) -> bool:
	var lacking := lacks(id)
	if lacking != &"":
		short.emit(lacking)
		return false
	var price: Dictionary = PRICES.get(id, {})
	for kind: StringName in price:
		add(kind, -price[kind])
	return true
