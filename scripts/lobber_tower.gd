class_name LobberTower
extends Tower
## A lobber tower of the knight's side: a clockwork staff sling on an oak trestle, in the hall's crimson and brass
## with a copper retort (tools/tower, --kind lobber). Each Loose throws a bomb of green elixir by the high arc
## into the scene's Bombs; where it comes down it bursts in the scene's Blasts. It passes over foes that a bomb
## already in the air will come down beside, so its bombs spread over a crowd.

const MODEL := preload("res://assets/models/lobber_tower.glb")
## The share of a blast's radius within which a bomb in the air already answers for a foe.
const ANSWERED := 0.6

## What a blast takes from a foe at its middle, the metres from it that it reaches, and how far it knocks a foe
## back from there. Two fell a grinner that stands in the middle of each.
@export var damage := 18.0
@export var radius := 3.0
@export var knock := 1.4

var _bombs: Bombs


func _init() -> void:
	model = MODEL
	lofted = true
	speed = 15.0
	reach = Vector2(6.0, 24.0)
	elevation = Vector2(45.0, 86.0)
	kick = 0.0
	scatter = 1.2


func _ready() -> void:
	super()
	_bombs = Bombs.over(self, missile())


func _own_looks() -> Dictionary[String, Material]:
	return {
		"copper": Looks.dull_brass(Color(0.86, 0.47, 0.30)),
		"leather": Looks.leather(Color(0.20, 0.115, 0.065), Color(0.10, 0.06, 0.04)),
		"glow": Bombs.elixir(),
	}


func _wants(foe: Health) -> bool:
	return not _bombs.falling_near(foe.figure().global_position, radius * ANSWERED)


func _loose(from: Vector3, velocity: Vector3, foe: Health) -> void:
	_bombs.loose(from, velocity, Ballistics.falls(from, velocity, _mark(foe).y), side, damage, radius, knock)
