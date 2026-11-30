// Folio's ink over the whole view, read from the depth and the normals the view leaves: a contour inside the edge
// of whatever stands against something farther off, a line along every fold where a surface turns sharply, and
// one where a figure's parts meet, each part's number being in its roughness (styles/folio/figure.gdshader says
// how). The grass, its roughness 1, is lines already and is drawn round by none.
//
// The pen's weight is a slow swell laid in the world under the line, heavier on the side turned from the sun and
// lighter far off, and the line strays a little from the edge it follows, as a hand's does. Widths are pixels at
// 1080 lines. It reads the screen not at all: the lines are blended over it.
shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;

#include "res://styles/folio/ink.gdshaderinc"

uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D normal_tex : hint_normal_roughness_texture, filter_nearest, repeat_disable;
uniform float contour = 1.9;
uniform float fold = 1.3;
// How far the weight swells and thins about its mean, how much heavier it is in shade, and how far a line strays.
uniform float swell = 0.45;
uniform float shaded = 0.55;
uniform float strays = 0.6;
// How steep a step in depth (as a share of the distance) and how sharp a fold (1 less the cosine) make a line.
uniform vec2 steps = vec2(0.012, 0.05);
uniform vec2 folds = vec2(0.22, 0.45);

float hash3(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float noise3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash3(i), hash3(i + vec3(1, 0, 0)), f.x), mix(hash3(i + vec3(0, 1, 0)), hash3(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash3(i + vec3(0, 0, 1)), hash3(i + vec3(1, 0, 1)), f.x), mix(hash3(i + vec3(0, 1, 1)), hash3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

// How strongly what lies `r` pixels round `uv` along the four ways falls away behind the depth `raw` there.
float stepped(vec2 uv, vec2 px, float r, float raw) {
	const vec2 ways[4] = { vec2(1.0, 0.0), vec2(0.0, 1.0), vec2(0.7071, 0.7071), vec2(0.7071, -0.7071) };
	float most = 0.0;
	for (int i = 0; i < 4; i++) {
		vec2 o = ways[i] * px * r;
		float ra = texture(depth_tex, uv + o).r;
		float rb = texture(depth_tex, uv - o).r;
		most = max(most, (2.0 * raw - ra - rb) / raw);
	}
	return smoothstep(steps.x, steps.y, most);
}

void fragment() {
	vec2 px = 1.0 / VIEWPORT_SIZE;
	float scale = VIEWPORT_SIZE.y / 1080.0;
	float raw0 = texture(depth_tex, SCREEN_UV).r;
	if (raw0 <= 0.0) {
		discard;
	}
	vec4 at0 = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, raw0, 1.0);
	vec3 world0 = (INV_VIEW_MATRIX * vec4(at0.xyz / at0.w, 1.0)).xyz;
	vec2 drift = vec2(noise3(world0 * 2.1 + 3.0), noise3(world0 * 2.1 + 17.0)) - 0.5;
	vec2 uv = SCREEN_UV + drift * strays * scale * px;
	float raw = texture(depth_tex, uv).r;
	vec4 own = texture(normal_tex, uv);
	if (raw <= 0.0 || own.w > 0.97) {
		discard;
	}
	vec4 at = INV_PROJECTION_MATRIX * vec4(uv * 2.0 - 1.0, raw, 1.0);
	vec3 here = at.xyz / at.w;
	float far = -here.z;
	vec3 world = (INV_VIEW_MATRIX * vec4(here, 1.0)).xyz;
	vec3 n = normalize(own.xyz * 2.0 - 1.0);
	vec3 sunward = normalize((VIEW_MATRIX * vec4(sun_way, 0.0)).xyz);
	float lit = dot(n, sunward);
	float swelling = noise3(world * 1.3) * 0.65 + noise3(world * 4.1 + 11.0) * 0.35;
	float weight = (1.0 + swell * (swelling - 0.5) * 2.0) * (1.0 + shaded * smoothstep(0.2, -0.3, lit))
		* mix(1.0, 0.55, smoothstep(10.0, 70.0, far));

	// the contour, on the near side of the step, its inner edge eased between two radii
	float w = contour * weight * scale;
	float r0 = max(floor(w), 1.0);
	float line = mix(stepped(uv, px, r0, raw), stepped(uv, px, r0 + 1.0, raw), clamp(w - r0, 0.0, 1.0)) * min(w, 1.0);

	// folds, drawn on the side of them away from the sun, and the meetings of parts, on the side of the later part;
	// on both sides as the line grows heavy
	float f = fold * weight * scale;
	float both = clamp(f - 1.0, 0.0, 1.0);
	const vec2 ways[4] = { vec2(1.0, 0.0), vec2(-1.0, 0.0), vec2(0.0, 1.0), vec2(0.0, -1.0) };
	float figure = step(0.4, own.w);
	float drawn = 0.0;
	for (int i = 0; i < 4; i++) {
		vec4 there = texture(normal_tex, uv + ways[i] * px);
		float raw_there = texture(depth_tex, uv + ways[i] * px).r;
		if (there.w > 0.97 || raw_there <= 0.0 || abs(raw_there - raw) > raw * 0.05) {
			continue;
		}
		vec3 m = normalize(there.xyz * 2.0 - 1.0);
		float sharp = smoothstep(folds.x, folds.y, 1.0 - dot(n, m)) * (dot(m, sunward) > lit ? 1.0 : both);
		float meets = figure * step(0.4, there.w) * step(0.022, abs(there.w - own.w)) * (there.w < own.w ? 1.0 : both);
		drawn = max(drawn, max(sharp, meets));
	}
	line = max(line, drawn * min(f, 1.0));
	ALBEDO = ink;
	ALPHA = clamp(line, 0.0, 1.0) * (1.0 - hazed(far));
}
