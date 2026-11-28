shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, depth_draw_never, fog_disabled, shadows_disabled;
// Over a paper model: folds worn pale along their creases, a dark seam where one sheet passes behind another,
// and behind it all a backdrop: 0 a sweep of one paper from `low` up to `high`, which the ground fades into
// between `sweep` metres, 1 cut-paper layers of cloud with a rayed paper sun. `pool` is where a lamp's pool of
// light on the table fades out, in metres from the middle.

uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D normals : hint_normal_roughness_texture, filter_nearest, repeat_disable;

uniform float crease = 0.35;
uniform float seam = 0.35;
uniform int backdrop = 0;
uniform vec3 low : source_color = vec3(0.9);
uniform vec3 high : source_color = vec3(0.8);
uniform vec3 layer_a : source_color = vec3(1.0);
uniform vec3 layer_b : source_color = vec3(1.0);
uniform vec3 layer_c : source_color = vec3(1.0);
uniform vec3 disc : source_color = vec3(1.0);
uniform vec3 sunward = vec3(0.0, 0.3, -1.0);
uniform vec2 sweep = vec2(100000.0, 200000.0);
uniform vec2 pool = vec2(100000.0, 200000.0);
uniform float vignette = 0.25;
uniform float warmth = 0.0;

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

float metres(vec2 uv, mat4 unproject) {
	vec4 v = unproject * vec4(uv * 2.0 - 1.0, texture(depth, uv).r, 1.0);
	return -v.z / v.w;
}

float hash1(float n) {
	return fract(sin(n * 91.3458) * 47453.5453);
}

float edge_of(int k, float a) {
	float f = 5.0 + float(k) * 2.0;
	float bumps = abs(sin(a * f + float(k) * 1.7)) * 0.6 + abs(sin(a * f * 2.3 + float(k) * 4.1)) * 0.4;
	return -0.015 + float(k) * 0.042 + bumps * 0.032;
}

vec3 layers(vec3 dir) {
	float e = asin(clamp(dir.y, -1.0, 1.0));
	float a = atan(dir.x, dir.z);
	vec3 tints[5] = { layer_a, mix(layer_a, layer_b, 0.5), layer_b, mix(layer_b, layer_c, 0.5), layer_c };
	vec3 col = high;
	vec3 s = normalize(sunward);
	vec3 right = normalize(cross(vec3(0.0, 1.0, 0.0), s));
	vec2 off = vec2(dot(dir, right), dot(dir, cross(s, right)));
	float rays = 0.085 + 0.022 * step(0.0, sin(atan(off.y, off.x) * 16.0));
	col = mix(col, mix(disc, high, 0.45), step(length(off), rays) * step(0.0, dot(dir, s)));
	col = mix(col, disc, step(length(off), 0.07) * step(0.0, dot(dir, s)));
	for (int k = 4; k >= 0; k--) {
		float top = edge_of(k, a);
		if (e < top) {
			col = tints[k] * (1.0 + 0.05 * hash1(float(k)));
		} else if (e < edge_of(k, a + 0.012) + 0.012) {
			col *= 0.8;
		}
	}
	return col;
}

void fragment() {
	vec2 px = 1.0 / VIEWPORT_SIZE;
	vec3 col = texture(screen, SCREEN_UV).rgb;
	float raw = texture(depth, SCREEN_UV).r;
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, 1.0, 1.0);
	vec3 dir = normalize((INV_VIEW_MATRIX * vec4(normalize(v.xyz / v.w), 0.0)).xyz);
	vec3 back = (backdrop == 1 ? layers(dir) : mix(low, high, smoothstep(-0.05, 0.5, dir.y)));
	if (raw < 0.000001) {
		col = back;
	} else {
		float d0 = metres(SCREEN_UV, INV_PROJECTION_MATRIX);
		vec3 n0 = texture(normals, SCREEN_UV).xyz * 2.0 - 1.0;
		float bend = 0.0;
		float gap = 0.0;
		for (int i = 0; i < 2; i++) {
			vec2 o = (i == 0 ? vec2(px.x, 0.0) : vec2(0.0, px.y));
			float ra = texture(depth, SCREEN_UV + o).r;
			float rb = texture(depth, SCREEN_UV - o).r;
			gap = max(gap, abs(ra + rb - 2.0 * raw) / max(raw, max(ra, rb)));
			bend = max(bend, 1.0 - dot(n0, texture(normals, SCREEN_UV + o).xyz * 2.0 - 1.0));
		}
		float cut = smoothstep(0.02, 0.06, gap);
		float fold = smoothstep(0.02, 0.2, bend) * (1.0 - cut);
		col = mix(col, col * 0.45, cut * seam);
		col += (vec3(1.0) - col) * fold * crease * 0.5;
		vec3 world = (INV_VIEW_MATRIX * vec4(normalize(v.xyz / v.w) * d0 / -normalize(v.xyz / v.w).z, 1.0)).xyz;
		col *= 1.0 - 0.93 * smoothstep(pool.x, pool.y, length(world.xz));
		col = mix(col, back, smoothstep(sweep.x, sweep.y, d0));
	}
	vec2 c = SCREEN_UV - 0.5;
	col *= 1.0 - vignette * dot(c, c) * 2.0;
	col *= mix(vec3(1.0), vec3(1.06, 1.0, 0.92), warmth);
	ALBEDO = col;
}
