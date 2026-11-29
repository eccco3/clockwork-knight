extends RefCounted
## The style sketches' takes the dev chose to build: gouache dusk, hand-painted. A take is its own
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
	var takes := [gouache()]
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
