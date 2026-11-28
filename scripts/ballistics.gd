class_name Ballistics
## How to throw a missile that only gravity turns, as the towers' arrows and bombs fly.

const GRAVITY := 9.8


## The velocity that takes a missile thrown at `speed` from `from` to `to`: by the flat arc, or `lofted` by the
## high one. Zero if `to` is out of its range.
static func launch(from: Vector3, to: Vector3, speed: float, lofted := false) -> Vector3:
	var level := (to - from) * Vector3(1, 0, 1)
	var far := level.length()
	var rise := to.y - from.y
	var v2 := speed * speed
	var root := v2 * v2 - GRAVITY * (GRAVITY * far * far + 2.0 * rise * v2)
	if far < 0.001 or root < 0.0:
		return Vector3.ZERO
	var angle := atan((v2 + (sqrt(root) if lofted else -sqrt(root))) / (GRAVITY * far))
	return (level / far * cos(angle) + Vector3.UP * sin(angle)) * speed


## The seconds a missile thrown at `velocity` takes from `from` to above or below `to`.
static func flight(from: Vector3, to: Vector3, velocity: Vector3) -> float:
	return ((to - from) * Vector3(1, 0, 1)).length() / maxf((velocity * Vector3(1, 0, 1)).length(), 0.001)


## Where a missile thrown at `velocity` from `from` comes down to `height`.
static func falls(from: Vector3, velocity: Vector3, height: float) -> Vector3:
	var t := (velocity.y + sqrt(maxf(velocity.y * velocity.y + 2.0 * GRAVITY * (from.y - height), 0.0))) / GRAVITY
	return Vector3(from.x + velocity.x * t, height, from.z + velocity.z * t)


## launch() at where a target now at `to`, moving steadily at `drift`, will be when the missile arrives.
static func intercept(from: Vector3, to: Vector3, drift: Vector3, speed: float, lofted := false) -> Vector3:
	var velocity := launch(from, to, speed, lofted)
	for i in 3:
		if velocity == Vector3.ZERO:
			break
		velocity = launch(from, to + drift * flight(from, to, velocity), speed, lofted)
	return velocity
