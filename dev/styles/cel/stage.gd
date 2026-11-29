extends "res://dev/styles/paper_ink_kit/stage.gd"
## The siege's stage for a cel take: the paper and ink kit's hill, sites, scatter and views, with the towers
## rethought (towers.gd), outlines as inverted hulls, a blast of cel-shaded puffs and the palette every take
## starts from. A take sets TITLE, IDEA and BUILD, which sheet.gd prints over its shots.

const Towers := preload("towers.gd")
const CEL := preload("cel.gdshader")
const HULL := preload("hull.gdshader")
const FINISH := preload("finish.gdshader")

const BASE := {
	skin = Color("b9d6c2"), hair = Color("2b2f45"), shirt = Color("f4efe2"), stripe = Color("c9c2b0"),
	braces = Color("c0392b"), shorts = Color("3b4a7a"), teeth = Color("ffffff"), mouth = Color("8c1c2b"),
	eye = Color("ffe14d"), pupil = Color("20182b"),
	wood = Color("e2b47c"), armour = Color("5d7fc9"), brass = Color("f2c14e"), tabard = Color("d8344a"),
	steel = Color("e8eef5"), plume = Color("d8344a"),
	oak = Color("a8703f"), red = Color("d8344a"), elixir = Color("7dff8a"), copper = Color("d9824a"),
	rope = Color("eadfb8"), dark = Color("3a3340"),
	stone = Color("cfc8bb"), stone_dark = Color("9e978e"), roof = Color("c8553d"), iron = Color("4a4f5c"),
	plaster = Color("efe6d0"), lantern = Color("ffd27a"),
}


## Builds the knight, both towers of `tower` (one of towers.gd's kinds, or a take's own builder called with the
## blockout, palette and whether it is a lobber) and four waddlers, stands them in `mat`, and with `outline` stands
## each one's hull in it too.
func figures(pal: Dictionary, grinner: Dictionary, knight: Dictionary, tower: Variant, mat: Material,
		outline: Material = null, seg := 16) -> void:
	var made: Array[Mesh] = []
	var names := ["knight", "arrow", "lobber", "grinner", "grinner", "grinner", "grinner"]
	for k in names.size():
		var b := Blockout.new()
		match k:
			0: Figures.knight(b, pal, knight)
			1, 2:
				if tower is Callable:
					tower.call(b, pal, k == 2)
				else:
					Towers.build(tower, b, pal, k == 2)
			_: Figures.grinner(b, pal, grinner, (k - 3) * 1.6)
		made.append(b.mesh(Blockout.Mode.SMOOTH, seg))
		triangles[names[k]] = b.triangles()
	stand(made[0], made[1], made[2], made.slice(3), mat)
	if outline == null:
		return
	var hulls: Array[Mesh] = []
	for m in made:
		hulls.append(hull_of(m))
	add_mesh(hulls[0], outline, knight_at, false)
	for i in sites.size():
		add_mesh(hulls[2] if lobbers[i] else hulls[1], outline, sites[i], false)
	for k in waddlers.size():
		add_mesh(hulls[3 + k % 4], outline, waddlers[k], false)


## A mesh's hull for hull.gdshader: its normals averaged wherever faces meet, so the pushed-out shell stays
## closed at hard corners.
static func hull_of(mesh: Mesh) -> ArrayMesh:
	var src := mesh.surface_get_arrays(0)
	var v: PackedVector3Array = src[Mesh.ARRAY_VERTEX]
	var n: PackedVector3Array = src[Mesh.ARRAY_NORMAL]
	var met := {}
	for i in v.size():
		var facing: Array = met.get_or_add(Vector3i((v[i] * 2000.0).round()), [])
		var fresh := true
		for m: Vector3 in facing:
			fresh = fresh and m.dot(n[i]) < 0.99
		if fresh:
			facing.append(n[i])
	var out := PackedVector3Array()
	out.resize(v.size())
	for i in v.size():
		var sum := Vector3.ZERO
		for m: Vector3 in met[Vector3i((v[i] * 2000.0).round())]:
			sum += m
		out[i] = sum.normalized() if sum.length() > 0.05 else n[i]
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = v
	arrays[Mesh.ARRAY_NORMAL] = out
	arrays[Mesh.ARRAY_COLOR] = src[Mesh.ARRAY_COLOR]
	var hull := ArrayMesh.new()
	hull.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return hull


## A blast as a cartoon cloud round blast_at: a flat bright `core`, shaded balls of `body` crowding it, `smoke`
## beyond them and `sparks` flying out.
func puffs(b: Blockout, core: Color, body: Color, smoke: Color, sparks: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var c := blast_at + Vector3(0, 1.3, 0)
	b.flat = 1.0
	b.ball(c, Vector3.ONE * 1.2, core)
	b.flat = 0.0
	for k in 16:
		var dir := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.25, 1), rng.randf_range(-1, 1)).normalized()
		var far := k >= 9
		b.ball(c + dir * (rng.randf_range(1.9, 2.5) if far else rng.randf_range(0.75, 1.2)),
			Vector3.ONE * (rng.randf_range(0.3, 0.6) if far else rng.randf_range(0.7, 1.0)), smoke if far else body)
	b.flat = 1.0
	for k in sparks:
		var dir := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.1, 1), rng.randf_range(-1, 1)).normalized()
		var from := rng.randf_range(2.3, 3.0)
		b.tube(c + dir * from, c + dir * (from + rng.randf_range(0.4, 1.1)), 0.06, 0.0, core, 4)
	b.flat = 0.0


## The plain beyond the hill.
func plain(mat: Material) -> void:
	var far := PlaneMesh.new()
	far.size = Vector2(3000, 3000)
	add_mesh(far, mat, Transform3D(Basis.IDENTITY, Vector3(0, -0.05, 0)), false)
