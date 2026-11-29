shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, depth_draw_never, fog_disabled, shadows_disabled;
// Prints the view as a copperplate engraving. Every surface has written its light and its lines
// (ink.gdshaderinc); here the lines are inked as wide as the dark asks: one set first, breaking into flicks
// where the tone is light, the crossing set in the dark, and both thinning away with distance as the air pales.
// An outline falls wherever depth or surface breaks, heavier near than far. The sky is ruled level, its lines
// swelling toward the zenith and under the drifting clouds, which are left bare inside their contours; the sun
// stands bare in rays toward `sunward`, and beyond the last ground the plain runs on in broken rules.
#include "ink.gdshaderinc"
#include "sheet.gdshaderinc"

uniform sampler2D screen : hint_screen_texture, filter_nearest, repeat_disable;
uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D normals : hint_normal_roughness_texture, filter_nearest, repeat_disable;

uniform vec3 sunward = vec3(0.0, 0.5, -0.85);
uniform float dim = 0.18;
uniform float line = 1.25;
uniform float inner = 0.55;
uniform vec2 air = vec2(14.0, 170.0);
uniform float drift = 0.004;

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

float metres(vec2 uv, mat4 unproject) {
	vec4 v = unproject * vec4(uv * 2.0 - 1.0, texture(depth, uv).r, 1.0);
	return -v.z / v.w;
}

// How strongly an outline falls here, r pixels wide: where depth breaks, by the bend in its reciprocal, which
// is straight across any flat surface, or where the surface turns. `nearest` is the nearer side, in metres.
float edge(vec2 uv, vec2 px, float r, mat4 unproject, out float nearest) {
	float d0 = metres(uv, unproject);
	float r0 = texture(depth, uv).r;
	nearest = r0;
	vec3 n0 = texture(normals, uv).xyz * 2.0 - 1.0;
	float gap = 0.0;
	float bend = 0.0;
	vec2 ways[4] = { vec2(1.0, 0.0), vec2(0.0, 1.0), vec2(0.7, 0.7), vec2(0.7, -0.7) };
	for (int i = 0; i < 4; i++) {
		vec2 o = ways[i] * px * r;
		float ra = texture(depth, uv + o).r;
		float rb = texture(depth, uv - o).r;
		gap = max(gap, abs(ra + rb - 2.0 * r0) / max(max(r0, max(ra, rb)), 0.0000001));
		nearest = max(nearest, max(ra, rb));
		bend = max(bend, 1.0 - dot(n0, texture(normals, uv + o).xyz * 2.0 - 1.0));
	}
	vec4 v = unproject * vec4(0.0, 0.0, nearest, 1.0);
	nearest = -v.z / v.w;
	return max(smoothstep(0.03, 0.08, gap), smoothstep(0.3, 0.7, bend) * inner * (1.0 - smoothstep(5.0, 22.0, d0)));
}

// The ink of the sky, or below the horizon of the far plain, toward `dir`.
float heavens(vec3 dir) {
	float high = asin(clamp(dir.y, -1.0, 1.0));
	float rule = ruled(high / 0.004, 5.5);
	vec2 over = dir.xz / max(dir.y + 0.12, 0.05) * 0.55 + vec2(TIME * drift, 4.0);
	float cloud = fbm(over);
	float under = fbm(over + vec2(0.0, 0.16)) - cloud;
	float body = smoothstep(0.50, 0.56, cloud) * smoothstep(0.0, 0.07, high);
	vec3 s = normalize(sunward);
	float off = acos(clamp(dot(dir, s), -1.0, 1.0));
	vec3 right = normalize(cross(vec3(0.0, 1.0, 0.0), s));
	float round_ = atan(dot(dir, cross(s, right)), dot(dir, right));
	float glory = 1.0 - smoothstep(0.05, 0.55, off);
	float share = mix(0.14 + 0.36 * smoothstep(0.0, 0.7, high) - 0.34 * glory, clamp(under * 7.0 - 0.04, 0.0, 0.62), body);
	float ink = cut(rule, share) * smoothstep(0.0, 0.012, high);
	float contour = (1.0 - smoothstep(0.5, 1.3, abs(cloud - 0.53) / max(fwidth(cloud), 0.000001)))
		* smoothstep(0.02, 0.09, high) * step(-0.02, under);
	ink = max(ink * (1.0 - 0.6 * body * step(under, 0.0)), contour);
	// the sun: a bare disc in its ring, and rays of unequal length that stop for the clouds
	float ray = abs(fract(round_ * 28.0 / 6.2832) - 0.5) * 2.0;
	float reach = 0.16 + 0.10 * hash2(vec2(floor(round_ * 28.0 / 6.2832), 3.0));
	float rays = (1.0 - smoothstep(0.10, 0.22, ray * off * 9.0)) * step(0.075, off) * step(off, reach) * (1.0 - body);
	float ring = 1.0 - smoothstep(0.0015, 0.004, abs(off - 0.055));
	ink = max(ink * step(0.055, off), max(rays, ring));
	// the plain beyond the ground: rules that break up and thin toward the horizon's own line
	float plain = cut(rule + 1.6 * noise2(vec2(dir.x / max(-dir.y, 0.01) * 0.4, high * 900.0)), 0.3) * smoothstep(0.0, -0.01, high);
	float horizon = 1.0 - smoothstep(0.0007, 0.0016, abs(high));
	return mix(max(plain, horizon), max(ink, horizon), step(0.0, high));
}

void fragment() {
	vec2 px = 1.0 / VIEWPORT_SIZE;
	vec2 frag = FRAGCOORD.xy;
	vec3 seen = texture(screen, SCREEN_UV).rgb;
	float raw = texture(depth, SCREEN_UV).r;
	float far = metres(SCREEN_UV, INV_PROJECTION_MATRIX);
	vec4 ray = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, 1.0, 1.0);
	float sky = heavens(normalize((INV_VIEW_MATRIX * vec4(normalize(ray.xyz / ray.w), 0.0)).xyz));

	float washed = step(3.5, seen.r);
	float haze = smoothstep(air.x, air.y, far) * 0.85;
	float tone = mix(dim + (1.0 - dim) * min(seen.r, 1.3), 1.0, haze);
	float dark = mix(clamp(1.0 - tone, 0.0, 1.0), 0.48, washed);
	float first = min(dark - 0.1, 0.8);
	float second = min((dark - 0.6) * 1.5, 0.6);
	float flick = 1.0 - smoothstep(0.0, 0.15, seen.b - first * 4.0 - 0.1);
	float ink = max(cut(seen.g, first) * max(flick, washed), cut(seen.b, second));
	ink = raw < 0.000001 ? sky : ink;

	float thick = line * (0.75 + 0.5 * noise2(frag * 0.011)) * mix(1.5, 0.8, smoothstep(2.0, 30.0, far));
	float nearest;
	float key = edge(SCREEN_UV, px, thick, INV_PROJECTION_MATRIX, nearest);
	ink = max(ink, key * (1.0 - smoothstep(air.x * 1.5, air.y * 1.5, nearest)));

	vec3 paper = sheet(frag, SCREEN_UV) * mix(vec3(1.0), WASH, washed * clamp(seen.r - 4.0, 0.0, 1.0) * step(0.000001, raw));
	ALBEDO = mix(paper, black(frag), ink);
}
