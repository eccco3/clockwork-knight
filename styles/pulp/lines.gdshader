// Pulp's ink lines, drawn over the whole view before it is toned: where depth breaks, round every silhouette, and
// where a surface creases. Depth breaks are found by the second difference of the raw depth, in which any flat
// plane is straight, so slopes seen at a glance are never inked, and only on their far side, so a line rings what
// stands in front without eating into it. A line takes its weight from the nearest surface within its reach: each
// material writes into its roughness, which no light here reads, a weight from the noise laid in its own space,
// so the weight swells and thins along a figure and travels with it. Lines thin with distance and fade before the
// far edge of the land, which never meets the sky in a line. What writes no weight at all, the haze's dots, the
// lens never sees: wherever it looks at one it reads what it is looking from.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, depth_draw_never, fog_disabled, shadows_disabled;

uniform sampler2D screen : hint_screen_texture, filter_nearest, repeat_disable;
uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D normals : hint_normal_roughness_texture, filter_nearest, repeat_disable;
uniform vec3 ink : source_color = vec3(0.043, 0.039, 0.063);
// Pixels from a break to a line's edge, at 720 rows to the screen; and how far the weight swells and thins it.
// A crease is inked on both its sides, so half as far. What stands well clear of what lies behind it, the second
// difference over `clear`, is ringed `bold` times as wide, so figures are bounded by a heavier line than they
// are drawn within.
uniform float line = 1.6;
uniform float swell = 0.65;
uniform float bold = 1.6;
uniform vec2 clear = vec2(0.2, 0.4);
// Metres over which lines thin to `thinnest` of their weight, and over which they fade away.
uniform vec2 thins = vec2(3.0, 30.0);
uniform float thinnest = 0.4;
uniform vec2 fades = vec2(60.0, 100.0);
// The second difference of raw depth, relative to it, over which a break is inked; how sharply a surface must
// turn (1 less the cosine) over which a crease is.
uniform vec2 breaks = vec2(0.02, 0.05);
uniform vec2 creases = vec2(0.3, 0.55);

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

// Whether what is seen at `uv` wrote no weight (the encoding keeps a dynamic surface's roughness at the far end).
bool unseen(vec2 uv) {
	float w = texture(normals, uv).w;
	return w < 0.002 || w > 0.998;
}

// The raw depth at `uv`, or `own` where the lens never sees what lies there.
float depth_at(vec2 uv, float own) {
	return unseen(uv) ? own : texture(depth, uv).r;
}

void fragment() {
	vec2 px = 1.0 / VIEWPORT_SIZE;
	float scale = VIEWPORT_SIZE.y / 720.0;
	float raw = texture(depth, SCREEN_UV).r;
	bool hidden = unseen(SCREEN_UV);
	float reach = line * scale * (1.0 + swell) * bold;
	float nearest = raw;
	vec2 where = SCREEN_UV;
	vec2 cross_[4] = { vec2(1.0, 0.0), vec2(-1.0, 0.0), vec2(0.0, 1.0), vec2(0.0, -1.0) };
	for (int i = 0; i < 4; i++) {
		vec2 uv = SCREEN_UV + cross_[i] * px * reach;
		float r = depth_at(uv, raw);
		if (r > nearest) {
			nearest = r;
			where = uv;
		}
	}
	vec3 col = texture(screen, SCREEN_UV).rgb;
	if (nearest > 0.0000001) {
		vec4 at = INV_PROJECTION_MATRIX * vec4(where * 2.0 - 1.0, nearest, 1.0);
		float far = -at.z / at.w;
		float weight = 1.0 + swell * (texture(normals, where).w * 2.0 - 1.0);
		float wide = line * scale * weight * mix(1.0, thinnest, smoothstep(thins.x, thins.y, far));
		float strength = smoothstep(0.35, 0.9, wide) * (1.0 - smoothstep(fades.x, fades.y, far));
		vec2 r = px * max(wide, 1.0);
		vec2 half_r = px * max(wide * 0.5, 1.0);
		vec2 bold_r = px * max(wide * bold, 1.0);
		vec3 n0 = texture(normals, SCREEN_UV).xyz * 2.0 - 1.0;
		float gap = 0.0;
		float clear_gap = 0.0;
		float bend = 0.0;
		vec2 taps[4] = { vec2(1.0, 0.0), vec2(0.0, 1.0), vec2(0.7071, 0.7071), vec2(0.7071, -0.7071) };
		for (int i = 0; i < 4; i++) {
			vec2 o = taps[i] * r;
			float ra = depth_at(SCREEN_UV + o, raw);
			float rb = depth_at(SCREEN_UV - o, raw);
			gap = max(gap, (ra + rb - 2.0 * raw) / max(raw, max(ra, rb)));
			vec2 b = taps[i] * bold_r;
			float ba = depth_at(SCREEN_UV + b, raw);
			float bb = depth_at(SCREEN_UV - b, raw);
			clear_gap = max(clear_gap, (ba + bb - 2.0 * raw) / max(raw, max(ba, bb)));
			vec2 h = taps[i] * half_r;
			if (!hidden && min(raw, min(texture(depth, SCREEN_UV + h).r, texture(depth, SCREEN_UV - h).r)) > 0.0000001) {
				vec3 na = unseen(SCREEN_UV + h) ? n0 : texture(normals, SCREEN_UV + h).xyz * 2.0 - 1.0;
				vec3 nb = unseen(SCREEN_UV - h) ? n0 : texture(normals, SCREEN_UV - h).xyz * 2.0 - 1.0;
				bend = max(bend, 1.0 - min(dot(n0, na), dot(n0, nb)));
			}
		}
		float drawn = max(max(smoothstep(breaks.x, breaks.y, gap), smoothstep(clear.x, clear.y, clear_gap)),
			smoothstep(creases.x, creases.y, bend));
		col = mix(col, ink, drawn * strength);
	}
	ALBEDO = col;
}
