class_name Stock
extends Node
## The scene's store of what things are built with, lumber, which a lumberyard (scripts/lumberyard.gd) adds as its
## lumberjacks bring logs in, and metal, which nothing yields yet; nothing spends either. One to a scene, made when first wanted: of(). The
## Hud shows it once there is one.

signal changed(kind: StringName, count: int)

const GROUP := &"stock"
const LUMBER := &"lumber"
const METAL := &"metal"

var _counts := {}


func _init() -> void:
	name = "Stock"


## The scene's stock, made beside the topmost Node3D above `near` if it has none.
static func of(near: Node3D) -> Stock:
	return Shared.of(near, GROUP, func() -> Node: return Stock.new()) as Stock


func count(kind: StringName) -> int:
	return _counts.get(kind, 0)


func add(kind: StringName, much: int) -> void:
	_counts[kind] = count(kind) + much
	changed.emit(kind, _counts[kind])
