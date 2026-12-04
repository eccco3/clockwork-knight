extends Node3D
## The playable scene: the hall and the knight at its spawn marker, facing down the hall to its middle.

const HALL := preload("res://scenes/hall.tscn")

var player: Player


func _ready() -> void:
	var hall := HALL.instantiate()
	add_child(hall)
	player = Player.new()
	player.name = "Player"
	var spawn := hall.get_node_or_null("PlayerSpawn") as Node3D
	var at := spawn.position if spawn else Vector3.ZERO
	player.position = at
	var to_middle := Vector2(-at.x, -at.z)
	player.rotation.y = atan2(to_middle.x, to_middle.y) if to_middle.length() > 0.5 else 0.0
	add_child(player)
