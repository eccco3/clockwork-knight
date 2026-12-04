class_name Grinner
extends Enemy
## A grinner, the walking one or the scuttler on all fours: an Enemy that fights with claws and teeth.
##
## pounce() leaps ahead; the walking grinner's swipe() and the scuttler's bite() strike in place. It shrugs blows
## off in a leap, and late in a swipe or bite. striking() is true while the claws or teeth can hit.
##
## It waddles straight at its target, pounces from mid range and swipes (the scuttler bites) up close. While an
## attack's hit window is open, the paths of its ATTACKS edges land the blow on whichever foe they cross. A blow it
## does not flinch from jolts its upper body.
##
## Where the bones of the Style's scene of it are not the realistic rig's, the scene's root says so in metadata:
## `edges`, each attack's pairs of bones by move, as ATTACKS' edges say them, besides Enemy's `flesh` and `jolted`
## as FLESH and JOLTED say them here.

## The knight's sword fells one in three blows.
const HEALTH := 30.0
const GIRTH := 0.3
const HEIGHT := 1.25
## Radians a second it turns at a full waddle.
const TURN := 2.2
## Its attacks, as Enemy's `attacks`, and each one's blow: what it takes, shoves and holds still, and its `edges`,
## pairs of bones `thickness` thick, which strike while its hit window is open.
const ATTACKS := {
	&"Swipe": {"reach": Vector2(0.0, 1.15), "rest": 1.5, "damage": 12.0, "shove": 0.3, "stop": 0.07, "track": 4.5,
		"lands": 0.0, "thickness": 0.06, "edges": [[&"forearm_l", &"middle_3_l"], [&"forearm_r", &"middle_3_r"]]},
	&"Bite": {"reach": Vector2(0.0, 1.1), "rest": 1.3, "damage": 12.0, "shove": 0.25, "stop": 0.07, "track": 5.0,
		"lands": 0.0, "thickness": 0.14, "edges": [[&"head", &"jaw"]]},
	&"Pounce": {"reach": Vector2(2.6, 5.0), "rest": 6.0, "damage": 22.0, "shove": 0.7, "stop": 0.1, "track": 3.0,
		"lands": 0.55, "thickness": 0.07, "edges": [[&"forearm_r", &"middle_3_r"], [&"forearm_l", &"middle_3_l"]]},
}
const JOLTED := {&"spine": 0.3, &"chest": 0.45, &"neck": 0.15, &"head": 0.3}
const FLESH := {&"hips": Vector2(0.13, 0.15), &"spine": Vector2(0.13, 0.16), &"chest": Vector2(0.12, 0.15),
	&"neck": Vector2(0.11, 0.05), &"head": Vector2(0.13, 0.10), &"thigh_l": Vector2(0.28, 0.065), &"thigh_r": Vector2(0.28, 0.065),
	&"shin_l": Vector2(0.27, 0.045), &"shin_r": Vector2(0.27, 0.045), &"upperarm_l": Vector2(0.30, 0.045),
	&"upperarm_r": Vector2(0.30, 0.045), &"forearm_l": Vector2(0.30, 0.04), &"forearm_r": Vector2(0.30, 0.04)}
const FALL_TURN := 12.0

var _strike := Strike.new(health)
var _striking_was := false
var _edges_of := {}


func _init() -> void:
	model = preload("res://assets/models/grinner.glb")
	toughness = HEALTH
	girth = GIRTH
	tall = HEIGHT
	turning = TURN
	fall_turn = FALL_TURN
	attacks = ATTACKS
	jolted = JOLTED
	flesh = FLESH


func _ready() -> void:
	super()
	var edges: Dictionary = _figure.get_meta(&"edges", {})
	for attack: StringName in attacks:
		_edges_of[attack] = edges.get(attack, attacks[attack].edges)


func revive() -> void:
	_striking_was = false
	super()


func pounce() -> void:
	_playback.travel(&"Pounce")


func swipe() -> void:
	_playback.travel(&"Swipe")


func bite() -> void:
	_playback.travel(&"Bite")


## Lands the current attack's blow on each foe its edges cross while its hit window is open.
func _land_blows() -> void:
	var open := striking() and health.alive()
	if open:
		if not _striking_was:
			var attack: Dictionary = attacks[move()]
			_strike.damage = attack.damage
			_strike.shove = attack.shove
			_strike.stop = attack.stop
			_strike.thickness = attack.thickness
			_strike.begin()
		for hit in _strike.sweep(_edges()):
			_stop = maxf(_stop, hit.stop)
	_striking_was = open


## The striking edges of the current attack where its bones are now.
func _edges() -> PackedVector3Array:
	var edges := PackedVector3Array()
	for pair: Array in _edges_of[move()]:
		for bone: StringName in pair:
			edges.append(_skel.global_transform * _skel.get_bone_global_pose(_skel.find_bone(bone)).origin)
	return edges
