class_name LobberTower
extends Tower
## A lobber tower of the knight's side: a clockwork staff sling on an oak trestle, in the hall's crimson and brass
## with a copper retort (tools/tower, --kind lobber). Each Loose throws a bomb of green elixir by the high arc
## into the scene's Bombs, a little off its aim by `scatter`; where it comes down it bursts in the scene's Blasts.
## It passes over foes that a bomb already in the air will come down beside, so its bombs spread over a crowd.

const MODEL := preload("res://assets/models/lobber_tower.glb")
## The share of a blast's radius within which a bomb in the air already answers for a foe.
const ANSWERED := 0.6

## What a blast takes from a foe at its middle, the metres from it that it reaches, and how far it knocks a foe
## back from there. Two fell a grinner that stands in the middle of each.
@export var damage := 18.0
@export var radius := 3.0
@export var knock := 1.4
## Degrees a bomb may stray from its aim.
@export var scatter := 1.2

static var _own: Dictionary[String, Material] = {}

var _bombs: Bombs


func _init() -> void:
	model = MODEL
	lofted = true
	speed = 15.0
	reach = Vector2(6.0, 24.0)
	elevation = Vector2(45.0, 86.0)
	kick = 0.0


func _ready() -> void:
	super()
	if _own.is_empty():
		_own = {
			"copper": Looks.dull_brass(Color(0.86, 0.47, 0.30)),
			"leather": Looks.leather(Color(0.20, 0.115, 0.065), Color(0.10, 0.06, 0.04)),
			"glow": Looks.elixir(Color(0.01, 0.16, 0.03), Color(0.42, 1.0, 0.30)),
		}
	_dress(_own)
	_bombs = Bombs.over(self, missile())


func _wants(foe: Health) -> bool:
	return not _bombs.falling_near(foe.figure().global_position, radius * ANSWERED)


func _loose(from: Vector3, velocity: Vector3, foe: Health) -> void:
	var stray := deg_to_rad(scatter)
	var aside := velocity.cross(Vector3.UP).normalized()
	var way := velocity.rotated(Vector3.UP, randfn(0.0, stray * 0.5)).rotated(aside, randfn(0.0, stray * 0.5))
	_bombs.loose(from, way, Ballistics.falls(from, way, _mark(foe).y), side, damage, radius, knock)
