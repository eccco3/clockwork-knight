extends RefCounted
## The style sketches' takes the dev chose to build: gouache dusk, hand-painted, and crystal dawn, faceted. A take is its own
## art direction: the figures' proportions, the palette, the painted light, the ground and grass, the sky and
## the screen treatment. `idea` and `build` caption its contact sheet. `sun` and `orb` are degrees round from
## behind the wide camera, then degrees up; a colour missing from `pal` comes from PAL.

const PAL := {
	"deep": Color(0.3, 0.2, 0.5), "deepen": 0.3,
	"skin": Color(0.74, 0.8, 0.7), "cap": Color(0.14, 0.12, 0.24), "shirt": Color(0.93, 0.86, 0.68),
	"shorts": Color(0.22, 0.27, 0.42), "braces": Color(0.62, 0.24, 0.16), "teeth": Color(1.0, 0.97, 0.82),
	"mouth": Color(0.3, 0.06, 0.12), "eye": Color(1.0, 0.86, 0.25), "pupil": Color(0.1, 0.05, 0.1),
	"wood": Color(0.88, 0.66, 0.42), "plate": Color(0.3, 0.38, 0.58), "trim": Color(1.0, 0.8, 0.28),
	"cloth": Color(0.1, 0.58, 0.55), "face": Color(0.97, 0.82, 0.66), "plume": Color(0.88, 0.16, 0.14),
	"steel": Color(0.84, 0.9, 0.97),
	"oak": Color(0.74, 0.5, 0.27), "brass": Color(0.98, 0.76, 0.26), "iron": Color(0.27, 0.27, 0.36),
	"red": Color(0.84, 0.17, 0.13), "flag": Color(0.9, 0.18, 0.14), "cord": Color(0.62, 0.52, 0.36),
	"copper": Color(0.92, 0.52, 0.3), "elixir": Color(0.45, 1.0, 0.3),
	"blast_core": Color(0.96, 1.0, 0.78), "blast_fire": Color(0.5, 0.95, 0.22), "blast_deep": Color(0.1, 0.52, 0.2),
	"blast_smoke": Color(0.2, 0.32, 0.26), "blast_pool": Color(0.42, 0.8, 0.25),
	"leaf": Color(0.3, 0.62, 0.26), "leaf_hi": Color(0.58, 0.78, 0.28), "leaf_low": Color(0.14, 0.34, 0.32),
	"bark": Color(0.5, 0.34, 0.22), "rock": Color(0.6, 0.6, 0.62)}


static func all() -> Array:
	var takes := [gouache(), dawn()]
	for take: Dictionary in takes:
		take["pal"].merge(PAL)
	return takes


static func gouache() -> Dictionary:
	return {
		"id": "gouache", "style": "painterly_hand", "title": "Gouache dusk",
		"idea": "Lank, stooping grinners with dragging claws and pointed caps, a slender knight and spindly towers, backlit by a low sun: flat gouache tones, orange rims, teal ground in contour bands.",
		"build": "Long-limbed rigs with their own slower gait; flat-tone albedo plus a rim-light shader, banded ground texture, wisp-card grass lit at the tips, layered matte hills. Paper grain and tone steps in one cheap pass.",
		"grinner": {"tall": 1.32, "head": Vector3(0.095, 0.11, 0.1), "leg": 0.4, "torso": 0.3, "hunch": 0.5, "neck": 0.05,
			"crane": 0.08, "belly": Vector2(0.085, 0.075), "chest": Vector2(0.1, 0.07), "hips": Vector2(0.075, 0.065),
			"arm": 0.52, "arm_r": 0.027, "leg_r": 0.033, "hand": 0.042, "claws": 1.7, "grin": 1.25, "grin_gape": 0.14,
			"grin_curl": 0.45, "eye": 0.02, "ear": 0.16, "nose": 0.06, "cap": "point", "cap_tall": 0.9,
			"foot": Vector3(0.035, 0.022, 0.085)},
		"knight": {"head": Vector3(0.05, 0.064, 0.056), "leg": 0.54, "torso": 0.27, "shoulders": 0.09, "waist": 0.048,
			"hip": 0.07, "limb": 0.78, "pauldron": 0.042, "skirt": 0.34, "flare": 0.13, "sword": 0.74, "blade": 0.014,
			"hand": 0.024, "foot": Vector3(0.028, 0.022, 0.065), "plume": 0.2, "cog": 0.024},
		"tower": {"deck": 2.9, "base": 0.8, "top": 0.5, "leg_r": 0.05, "deck_r": 0.9, "engine": 0.92, "gears": 0.9,
			"flag": 1.5, "shield": 0.85, "brace": 0.02, "lean": 0.04},
		"pal": {"deep": Color(0.2, 0.14, 0.4), "deepen": 0.25,
			"skin": Color(0.72, 0.7, 0.8), "cap": Color(0.24, 0.1, 0.28), "shirt": Color(0.88, 0.74, 0.66),
			"shorts": Color(0.2, 0.17, 0.38), "braces": Color(0.7, 0.3, 0.25), "teeth": Color(1.0, 0.92, 0.72),
			"eye": Color(1.0, 0.6, 0.2), "wood": Color(0.82, 0.58, 0.42), "plate": Color(0.24, 0.24, 0.48),
			"trim": Color(1.0, 0.72, 0.32), "cloth": Color(0.12, 0.48, 0.52), "plume": Color(0.9, 0.2, 0.35),
			"oak": Color(0.58, 0.36, 0.28), "brass": Color(1.0, 0.7, 0.32), "red": Color(0.78, 0.17, 0.22),
			"flag": Color(0.86, 0.2, 0.26), "leaf": Color(0.16, 0.3, 0.4), "leaf_low": Color(0.1, 0.14, 0.3),
			"bark": Color(0.2, 0.14, 0.28), "blast_smoke": Color(0.16, 0.2, 0.3)},
		"sun": Vector2(162.0, 8.0), "orb": Vector2(166.0, 5.6), "portrait_turn": 120.0, "knight_turn": 30.0,
		"surface": {"shade_col": Color(0.4, 0.34, 0.66), "mid_col": Color(0.8, 0.8, 0.92), "lit_col": Color(1.0, 0.74, 0.48),
			"lit_gain": 1.25, "t_shade": 0.5, "t_lit": 0.6, "soft": 0.02, "brush": 0.08, "brush_scale": 5.0, "streak": 0.5,
			"rim_col": Color(1.0, 0.62, 0.3), "rim_gain": 1.5, "rim_power": 2.4, "mottle": 0.08,
			"sky_col": Color(0.1, 0.08, 0.16), "omni": 1.6,
			"haze_col": Color(0.86, 0.56, 0.6), "haze_far": Color(0.98, 0.7, 0.5), "haze": 0.0034},
		"ground": {"low": Color(0.16, 0.36, 0.42), "high": Color(0.26, 0.5, 0.44), "dirt": Color(0.5, 0.4, 0.44),
			"far": Color(0.4, 0.4, 0.56), "worn": 0.7,
			"surface": {"dab_freq": 0.42, "dab_len": 9.0, "dab_val": 0.4, "dab_hue": 0.06, "dab_body": 0.0, "dab_wobble": 0.8,
				"brush": 0.05, "streak": 0.0, "shade_col": Color(0.56, 0.5, 0.86)}},
		"grass": {"kind": "wisp", "root": Color(0.14, 0.32, 0.4), "tip": Color(1.0, 0.72, 0.42), "per_m2": 4.0,
			"tall": 0.42, "vary": Color(0.8, 0.85, 1.0), "thin": 0.15, "clump": 0.2},
		"sky": {"zenith": Color(0.2, 0.22, 0.52), "middle": Color(0.76, 0.42, 0.56), "horizon": Color(1.0, 0.74, 0.42),
			"below": Color(0.95, 0.66, 0.5), "mid_at": 0.4, "top": 0.4, "clouds": 2, "cloud_lit": Color(1.0, 0.62, 0.42),
			"cloud_dark": Color(0.52, 0.3, 0.52), "cover": 0.54, "orb_col": Color(1.0, 0.84, 0.5), "orb_size": 0.045,
			"orb_gain": 1.7, "halo_col": Color(1.0, 0.6, 0.25), "halo": 0.6, "halo_power": 14.0},
		"props": {"trees": [{"kind": "poplar", "count": 60, "tall": 9.0, "from": 36.0}],
			"hills": [{"count": 8, "far": 200.0, "wide": 80.0, "tall": 12.0, "col": Color(0.26, 0.26, 0.5)},
				{"count": 8, "far": 300.0, "wide": 110.0, "tall": 20.0, "col": Color(0.44, 0.34, 0.6)},
				{"count": 8, "far": 400.0, "wide": 140.0, "tall": 30.0, "col": Color(0.66, 0.44, 0.62)}]},
		"blast": {"kind": "billow", "light": 3.0},
		"glow": {"intensity": 0.7, "threshold": 1.15},
		"finish": {"grain": 0.14, "grain_px": 2.5, "steps": 9.0, "saturation": 1.06, "vignette": 0.28,
			"vignette_col": Color(0.16, 0.08, 0.3)},
	}


static func dawn() -> Dictionary:
	return {
		"id": "dawn", "style": "faceted_flat", "title": "Crystal dawn",
		"idea": "Few, large, confident facets in pastel dawn light: wedge-bodied grinners with pointed caps and shard claws, a knight of clean planes, obelisk trestles, a hill of big mint triangles and long cool shadows.",
		"build": "Hand-cut meshes of 600-1,500 triangles with authored facets, vertex colour only, one flat-shaded material for everything; a faceted gradient sky. The cheapest take of all nine and the easiest to keep consistent.",
		"form": {"flat": true, "detail": 0.6, "jitter": 0.07},
		"grinner": {"head": Vector3(0.12, 0.13, 0.12), "leg": 0.36, "torso": 0.32, "hunch": 0.25,
			"chest": Vector2(0.14, 0.085), "belly": Vector2(0.09, 0.075), "hips": Vector2(0.07, 0.06), "arm": 0.4,
			"arm_r": 0.028, "hand": 0.04, "claws": 1.5, "ear": 0.14, "nose": 0.07, "fangs": true, "grin": 1.1,
			"grin_gape": 0.2, "eye": 0.03, "cap": "point", "cap_tall": 0.5},
		"knight": {"skirt": 0.3, "flare": 0.22, "pauldron": 0.07, "plume": 0.15, "sword": 0.7, "blade": 0.026,
			"shoulders": 0.11},
		"tower": {"deck": 2.6, "base": 1.1, "top": 0.5, "leg_r": 0.07, "deck_r": 0.95, "flag": 1.2},
		"pal": {"deep": Color(0.4, 0.36, 0.7), "deepen": 0.15,
			"skin": Color(0.72, 0.8, 0.84), "cap": Color(0.22, 0.22, 0.4), "shirt": Color(0.98, 0.9, 0.8),
			"shorts": Color(0.32, 0.32, 0.54), "braces": Color(1.0, 0.45, 0.4), "wood": Color(0.96, 0.76, 0.56),
			"plate": Color(0.42, 0.52, 0.78), "trim": Color(1.0, 0.82, 0.42), "cloth": Color(0.2, 0.72, 0.66),
			"plume": Color(1.0, 0.42, 0.36), "oak": Color(0.82, 0.6, 0.42), "red": Color(0.96, 0.38, 0.32),
			"flag": Color(1.0, 0.42, 0.36), "leaf": Color(0.3, 0.62, 0.56), "leaf_low": Color(0.2, 0.4, 0.52),
			"rock": Color(0.7, 0.68, 0.76), "bark": Color(0.5, 0.4, 0.45), "blast_smoke": Color(0.5, 0.56, 0.64)},
		"sun": Vector2(-105.0, 17.0), "shadow_blur": 0.4, "portrait_turn": 40.0,
		"surface": {"shade_col": Color(0.52, 0.5, 0.8), "mid_col": Color(0.84, 0.8, 0.86), "lit_col": Color(1.0, 0.93, 0.82),
			"lit_gain": 1.15, "t_shade": 0.4, "t_lit": 0.7, "soft": 0.18, "sky_col": Color(0.08, 0.1, 0.16),
			"haze_col": Color(1.0, 0.82, 0.74), "haze_far": Color(1.0, 0.84, 0.72), "haze": 0.006},
		"ground": {"cell": 2.6, "ragged": 0.8, "low": Color(0.46, 0.72, 0.6), "high": Color(0.76, 0.86, 0.56),
			"dirt": Color(0.92, 0.76, 0.62), "far": Color(0.7, 0.76, 0.8), "tone_amt": 0.5,
			"tones": [Color(0.5, 0.78, 0.56), Color(0.62, 0.82, 0.6), Color(0.4, 0.68, 0.62)]},
		"grass": {"kind": "shard", "root": Color(0.42, 0.7, 0.56), "tip": Color(0.92, 0.96, 0.62), "per_m2": 0.5,
			"tall": 0.45, "vary": Color(0.8, 0.9, 1.0)},
		"sky": {"zenith": Color(0.3, 0.46, 0.76), "middle": Color(0.76, 0.66, 0.82), "horizon": Color(1.0, 0.82, 0.66),
			"below": Color(1.0, 0.82, 0.74), "facets": 2.0, "orb_size": 0.0},
		"props": {"trees": [{"kind": "pine", "count": 60, "tall": 7.0, "from": 34.0}, {"kind": "rock", "count": 30, "tall": 1.6, "from": 24.0, "to": 70.0}],
			"hills": [{"count": 7, "far": 240.0, "wide": 90.0, "tall": 40.0, "col": Color(0.6, 0.66, 0.8)},
				{"count": 7, "far": 380.0, "wide": 120.0, "tall": 75.0, "col": Color(0.82, 0.72, 0.82)}]},
		"blast": {"kind": "shard", "spikes": 22, "spike_r": 0.07, "lobes": 6, "puffs": 5, "light": 0.0},
		"finish": {"saturation": 1.06, "vignette": 0.12, "vignette_col": Color(0.3, 0.2, 0.5)},
	}
