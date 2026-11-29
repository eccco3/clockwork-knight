shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, depth_draw_never, fog_disabled, shadows_disabled;
// Lays what wash.gdshader painted onto a sheet as wet paint and brush line. The washes wander off their forms
// and bleed, pool darker along their edges, bloom and granulate in the paper's tooth, and fade to bare paper in
// the distance. The outline is a brush's: heavy under and behind a form, tapering to nothing on its lit side,
// breaking where the brush runs dry, finer beyond `reach` metres. Skies: 0 bare paper with washed hills in mist
// and a red sun, 1 a wet graded wash with clouds left white, 2 a night wash with a bare moon. seal stamps a red
// seal in the corner.

uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D normals : hint_normal_roughness_texture, filter_nearest, repeat_disable;

uniform vec3 paper : source_color = vec3(0.93, 0.9, 0.82);
uniform vec3 ink : source_color = vec3(0.05, 0.05, 0.07);
uniform float line = 2.2;
uniform float taper = 0.8;
uniform float reach = 14.0;
uniform float dry = 0.4;
uniform float bleed = 5.0;
uniform float pool = 0.5;
uniform float bloom = 0.3;
uniform float tooth = 0.4;
uniform float splatter = 0.0;
uniform int sky = 0;
uniform vec3 sky_high : source_color = vec3(0.4, 0.6, 0.85);
uniform vec3 sky_low : source_color = vec3(1.0);
uniform vec3 orb : source_color = vec3(0.85, 0.25, 0.15);
uniform vec3 sunward = vec3(0.0, 0.3, -1.0);
uniform vec2 mist = vec2(50.0, 160.0);
uniform bool seal = false;

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

float hash2(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float noise2(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash2(i), hash2(i + vec2(1, 0)), f.x), mix(hash2(i + vec2(0, 1)), hash2(i + vec2(1, 1)), f.x), f.y);
}

float fbm(vec2 p) {
	return noise2(p) * 0.5 + noise2(p * 2.1 + 3.7) * 0.3 + noise2(p * 4.3 + 9.1) * 0.2;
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
	return max(smoothstep(0.03, 0.08, gap), smoothstep(0.4, 0.8, bend) * 0.6 * step(d0, 500.0));
}

vec3 painted(vec2 uv, vec3 dir, vec2 frag) {
	if (texture(depth, uv).r > 0.000001) {
		return texture(screen, uv).rgb;
	}
	float e = asin(clamp(dir.y, -1.0, 1.0));
	float a = atan(dir.x, dir.z);
	vec3 s = normalize(sunward);
	vec3 right = normalize(cross(vec3(0.0, 1.0, 0.0), s));
	float off = length(vec2(dot(dir, right), dot(dir, cross(s, right)))) + 2.0 * step(dot(dir, s), 0.0);
	if (sky == 0) {
		vec3 t = vec3(1.0);
		t = mix(t, orb, 1.0 - smoothstep(0.075, 0.08, off));
		for (int k = 0; k < 2; k++) {
			float ridge = 0.035 + float(k) * 0.03 + 0.07 * fbm(vec2(a * (2.5 + float(k)), float(k) * 9.0));
			float body = 1.0 - smoothstep(ridge - 0.004, ridge + 0.004, e);
			t = mix(t, mix(vec3(1.0), ink * 6.0, (0.42 - float(k) * 0.2) * smoothstep(-0.02, ridge, e)), body);
		}
		return t;
	} else if (sky == 1) {
		float cloud = fbm(vec2(a * 5.0, e * 16.0) + 5.0) * 0.7 + 0.45 * fbm(frag * 0.005);
		vec3 t = mix(sky_low, sky_high, smoothstep(0.0, 0.45, e + 0.1 * fbm(frag * 0.003)));
		return mix(t, vec3(1.0), smoothstep(0.52, 0.72, cloud));
	}
	vec3 t = mix(sky_low, sky_high, smoothstep(-0.02, 0.4, e + 0.12 * fbm(frag * 0.004)));
	t = mix(t, vec3(1.0), (1.0 - smoothstep(0.06, 0.4, off)) * 0.5);
	t = mix(t, vec3(1.6), 1.0 - smoothstep(0.058, 0.064, off));
	return t + vec3(1.5) * step(0.9975, hash2(floor(frag / 3.0))) * step(0.3, off) * step(0.03, e);
}

void fragment() {
	vec2 px = 1.0 / VIEWPORT_SIZE;
	vec2 frag = FRAGCOORD.xy;
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, 1.0, 1.0);
	vec3 dir = normalize((INV_VIEW_MATRIX * vec4(normalize(v.xyz / v.w), 0.0)).xyz);
	float d0 = metres(SCREEN_UV, INV_PROJECTION_MATRIX);
	float land = step(0.000001, texture(depth, SCREEN_UV).r);

	vec2 wander = (vec2(fbm(frag * 0.012), fbm(frag * 0.012 + 31.0)) - 0.5) * bleed * px * 2.0;
	vec3 t = vec3(0.0);
	vec3 around = vec3(0.0);
	for (int i = 0; i < 6; i++) {
		vec2 o = vec2(cos(float(i) * 1.047), sin(float(i) * 1.047)) * px * bleed;
		t += painted(SCREEN_UV + wander + o * 0.35, dir, frag) / 6.0;
		around += painted(SCREEN_UV + wander + o * 1.3, dir, frag) / 6.0;
	}
	float value = dot(t, vec3(0.3, 0.59, 0.11));
	float rim = clamp((dot(around, vec3(0.3, 0.59, 0.11)) - value) * 3.0, 0.0, 1.0);
	t *= 1.0 - pool * rim * 0.6;
	float grain = noise2(frag * 0.55) * 0.6 + noise2(frag * 1.7) * 0.4;
	float blot = fbm(frag * 0.006 + 11.0);
	vec3 thin = clamp(t, vec3(0.001), vec3(1.0));
	thin = pow(thin, vec3(1.0 + bloom * (blot - 0.5) * 2.0 + tooth * (grain - 0.5) * 1.6));
	t = mix(thin, t, step(1.0, max(t.r, max(t.g, t.b))));
	t = mix(t, vec3(1.0), smoothstep(mist.x, mist.y, d0) * land);

	vec3 n = texture(normals, SCREEN_UV).xyz * 2.0 - 1.0;
	vec3 sun_view = normalize((VIEW_MATRIX * vec4(normalize(sunward), 0.0)).xyz);
	float weight = mix(1.0, smoothstep(0.75, -0.35, dot(n, sun_view)) * 1.7, taper * land);
	weight *= 0.6 + 0.8 * fbm(frag * 0.02 + 70.0);
	weight *= mix(1.0, clamp(reach / d0, 0.3, 1.0), land);
	vec2 jog = (vec2(noise2(frag * 0.04), noise2(frag * 0.04 + 9.0)) - 0.5) * px * 3.0;
	float nearest;
	float key = edge(SCREEN_UV + jog, px, max(line * weight, 0.01), INV_PROJECTION_MATRIX, nearest) * smoothstep(0.12, 0.3, weight);
	key *= mix(1.0, smoothstep(0.3, 0.5, noise2(frag * 0.07) * 0.7 + noise2(frag * 0.6) * 0.3), dry);
	key *= 1.0 - smoothstep(mist.x, mist.y, nearest);
	t = mix(t, ink, key);

	float dots = step(1.0 - 0.0016 * splatter, hash2(floor(frag / 5.0)))
		* step(length(fract(frag / 5.0) - 0.5), 0.2 + 0.25 * hash2(floor(frag / 5.0) + 3.0));
	dots *= step(0.55, fbm(frag * 0.004 + 50.0));
	t = mix(t, ink, dots);
	if (seal) {
		vec2 at = (frag - (VIEWPORT_SIZE - vec2(150.0, 150.0))) / 84.0;
		if (at.x > 0.0 && at.x < 1.0 && at.y > 0.0 && at.y < 1.0) {
			float carved = step(0.12, min(min(at.x, 1.0 - at.x), min(at.y, 1.0 - at.y)))
				* step(abs(fract(at.x * 3.0 + 0.5 * floor(at.y * 2.0)) - 0.5), 0.14 + 0.1 * step(0.5, at.y));
			t = mix(orb * (0.85 + 0.3 * noise2(frag * 0.4)), t, carved);
		}
	}

	vec3 sheet = paper * (1.0 - 0.06 * grain - 0.07 * fbm(SCREEN_UV * vec2(4.0, 2.5) + 2.0));
	vec3 col = sheet * min(t, vec3(1.0));
	float most = max(t.r, max(t.g, t.b));
	col = mix(col, vec3(0.97, 0.96, 0.92) * t / max(most, 1.0), clamp(most - 1.0, 0.0, 1.0));
	ALBEDO = col;
}
