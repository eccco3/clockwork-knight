shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, depth_draw_never, fog_disabled, shadows_disabled;
// Prints what ink.gdshader drew onto a sheet: an inked outline wherever depth or surface breaks, a sky, the
// sheet's own tone and grain, and white heightening where the picture asks more than bare paper. Skies: 0 ruled
// lines that swell under the clouds and stop for them, 1 a woodcut's rayed sun and scalloped clouds, 2 a night
// hatched dark with a heightened moon. shift prints the washes out of register with the key lines.

uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D normals : hint_normal_roughness_texture, filter_nearest, repeat_disable;

uniform vec3 paper : source_color = vec3(0.93, 0.89, 0.8);
uniform vec3 ink : source_color = vec3(0.05, 0.04, 0.04);
uniform float line = 1.3;
uniform float wobble = 0.0;
uniform float inner = 0.6;
uniform bool doubled = false;
uniform int sky = 0;
uniform vec3 sky_wash : source_color = vec3(1.0);
uniform vec3 sunward = vec3(0.0, 0.3, -1.0);
uniform float laid = 0.6;
uniform float foxing = 0.4;
uniform vec2 shift = vec2(0.0);
uniform float border = 0.0;
uniform vec2 air = vec2(60.0, 220.0);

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
	return max(smoothstep(0.03, 0.08, gap), smoothstep(0.3, 0.7, bend) * inner * step(d0, 500.0));
}

float ruled(float at, float share, float soft) {
	float d = abs(fract(at) - 0.5) * 2.0;
	return 1.0 - smoothstep(share - soft, share + soft, 1.0 - d);
}

vec3 heavens(vec3 dir, vec2 frag) {
	float e = asin(clamp(dir.y, -1.0, 1.0));
	float a = atan(dir.x, dir.z);
	vec2 over = dir.xz / max(dir.y + 0.12, 0.05);
	vec3 s = normalize(sunward);
	vec3 right = normalize(cross(vec3(0.0, 1.0, 0.0), s));
	vec2 off = vec2(dot(dir, right), dot(dir, cross(s, right)));
	float faces = step(0.0, dot(dir, s));
	if (sky == 0) {
		float cloud = fbm(over * 0.55 + 4.0);
		float under = fbm(over * 0.55 + 4.0 + vec2(0.0, 0.16)) - cloud;
		float body = smoothstep(0.5, 0.58, cloud);
		float share = mix(0.2 + 0.3 * smoothstep(0.0, 0.5, e), 0.08 + clamp(under * 5.0, 0.0, 0.55), body);
		share *= smoothstep(0.0, 0.05, e) * (1.0 - body * smoothstep(-0.02, -0.08, under));
		return mix(vec3(1.0), ink, ruled(e / 0.0055, share, 0.2));
	} else if (sky == 1) {
		vec3 t = mix(vec3(1.0), sky_wash, smoothstep(0.02, 0.35, e));
		float cloud = fbm(vec2(a * 3.0, e * 14.0) + 2.0) + 0.08 * abs(sin(a * 34.0)) - 0.25 * smoothstep(0.1, 0.0, e);
		t = mix(t, vec3(1.0), smoothstep(0.6, 0.62, cloud));
		float rim = 1.0 - smoothstep(1.6, 2.6, abs(cloud - 0.61) / max(fwidth(cloud), 0.00001));
		float rays = step(length(off), 0.3) * step(0.115, length(off)) * step(0.55, abs(sin(atan(off.y, off.x) * 10.0)));
		float orb = 1.0 - smoothstep(0.004, 0.007, abs(length(off) - 0.085));
		t = mix(t, vec3(1.0, 0.86, 0.45), step(length(off), 0.085) * faces);
		return mix(t, ink, max(rim * smoothstep(0.03, 0.06, e), max(rays, orb) * faces));
	}
	float moon = step(length(off), 0.05) * faces;
	float halo = (1.0 - smoothstep(0.05, 0.3, length(off))) * faces;
	float cloud = fbm(vec2(a * 2.5, e * 10.0) + 7.0);
	float lit = smoothstep(0.5, 0.75, cloud) * (0.25 + halo);
	vec2 turned = vec2(frag.x + frag.y, frag.x - frag.y) * 0.7071;
	float night = ruled(turned.x / 7.0, 0.2 + 0.4 * smoothstep(0.0, 0.5, e) - halo * 0.6, 0.25);
	float glow = ruled(turned.y / 6.0, clamp(lit * 1.2 + halo * 0.5 - 0.1, 0.0, 0.7), 0.25);
	return mix(vec3(1.0), ink, night * (1.0 - moon)) + vec3(max(glow * 0.9, moon));
}

void fragment() {
	vec2 px = 1.0 / VIEWPORT_SIZE;
	vec2 frag = FRAGCOORD.xy;
	vec2 wander = (vec2(noise2(frag * 0.03), noise2(frag * 0.03 + 40.0)) - 0.5) * wobble * px * 2.0;
	float raw = texture(depth, SCREEN_UV).r;
	float d0 = metres(SCREEN_UV, INV_PROJECTION_MATRIX);
	vec3 t = texture(screen, SCREEN_UV + shift * px).rgb;
	if (shift != vec2(0.0)) {
		float key = 1.0 - smoothstep(0.12, 0.3, max(t.r, max(t.g, t.b)));
		vec3 here = texture(screen, SCREEN_UV).rgb;
		float key_here = 1.0 - smoothstep(0.12, 0.3, max(here.r, max(here.g, here.b)));
		t = mix(mix(t, vec3(1.0), key), ink, key_here);
	}
	if (raw < 0.000001) {
		vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, 1.0, 1.0);
		t = heavens(normalize((INV_VIEW_MATRIX * vec4(normalize(v.xyz / v.w), 0.0)).xyz), frag);
	} else {
		t = mix(t, vec3(1.0), smoothstep(air.x, air.y, d0) * 0.85);
	}
	float thick = line * (0.75 + 0.5 * noise2(frag * 0.011));
	float nearest;
	float also;
	float key = edge(SCREEN_UV + wander, px, thick, INV_PROJECTION_MATRIX, nearest);
	if (doubled) {
		key = max(key, 0.7 * edge(SCREEN_UV - wander * 1.7 + px * 1.5, px, thick * 0.7, INV_PROJECTION_MATRIX, also));
	}
	key *= 1.0 - smoothstep(air.x, air.y, nearest);
	t = mix(t, ink * (1.0 + 2.5 * noise2(frag * 0.7) * noise2(frag * 0.13)), key);
	if (border > 0.0) {
		vec2 from = min(frag, VIEWPORT_SIZE - frag);
		float inset = min(from.x, from.y);
		t = mix(t, vec3(1.0), step(inset, border));
		t = mix(t, ink, max(step(abs(inset - border), 2.2), step(abs(inset - border + 7.0), 0.8)));
	}
	float fibre = noise2(frag * 0.9) * 0.5 + noise2(frag * vec2(0.08, 0.5)) * 0.5;
	float lines = 0.5 + 0.5 * sin(frag.y * 1.2566) + 1.5 * step(0.985, fract(frag.x / 130.0));
	vec3 sheet = paper * (1.0 - 0.07 * fibre - laid * 0.03 * lines - foxing * 0.14 * fbm(SCREEN_UV * vec2(5.0, 3.0)));
	vec3 col = sheet * min(t, vec3(1.0));
	float most = max(t.r, max(t.g, t.b));
	col = mix(col, vec3(0.96, 0.95, 0.9) * t / max(most, 1.0), clamp(most - 1.0, 0.0, 1.0));
	ALBEDO = col;
}
