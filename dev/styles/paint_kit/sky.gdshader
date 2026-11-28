shader_type sky;
// The sketches' skies: a three-colour gradient, smooth, banded or cut into facets; a sun or moon; painted
// clouds of three kinds; stars; and brush dabs flowing in swirls, slabs or streaks.

#include "res://dev/styles/paint_kit/paint.gdshaderinc"

uniform vec3 zenith : source_color = vec3(0.2, 0.4, 0.8);
uniform vec3 middle : source_color = vec3(0.5, 0.7, 0.9);
uniform vec3 horizon : source_color = vec3(0.8, 0.9, 1.0);
uniform vec3 below : source_color = vec3(0.7, 0.8, 0.9);
uniform float mid_at = 0.3;
uniform float top = 0.5;
uniform float bands = 0.0;
uniform float facets = 0.0;
uniform vec3 orb_dir = vec3(0.0, 0.5, -1.0);
uniform vec3 orb_col : source_color = vec3(1.0, 1.0, 0.9);
uniform float orb_size = 0.03;
uniform float orb_gain = 1.0;
uniform vec3 halo_col : source_color = vec3(1.0, 0.9, 0.6);
uniform float halo = 0.0;
uniform float halo_power = 8.0;
uniform int clouds = 0;
uniform vec3 cloud_lit : source_color = vec3(1.0, 1.0, 1.0);
uniform vec3 cloud_dark : source_color = vec3(0.6, 0.65, 0.8);
uniform float cover = 0.5;
uniform float cloud_scale = 1.0;
uniform float stars = 0.0;
uniform int flow = 0;
uniform float dab_freq = 0.0;
uniform float dab_len = 0.3;
uniform float dab_val = 0.2;
uniform float dab_hue = 0.1;
uniform float dab_gap = 0.0;
uniform float dab_body = 0.3;
uniform float fleck = 0.0;
uniform vec3 fleck_a : source_color = vec3(1.0, 0.9, 0.3);
uniform vec3 fleck_b : source_color = vec3(0.9, 0.95, 1.0);
uniform vec3 under_col : source_color = vec3(0.05, 0.08, 0.2);

vec3 gradient(float y) {
	float h = clamp(y / top, 0.0, 1.0);
	if (bands > 0.0) {
		h = (floor(pow(h, 0.6) * bands) + 0.5) / bands;
		h = pow(h, 1.0 / 0.6);
	}
	vec3 col = mix(horizon, middle, smoothstep(0.0, mid_at, h));
	return mix(col, zenith, smoothstep(mid_at, 1.0, h));
}

void sky() {
	vec3 d = normalize(EYEDIR);
	float y = d.y;
	vec3 col;
	if (facets > 0.0) {
		vec2 q = vec2(atan(d.x, d.z) * 2.5, asin(clamp(y, -1.0, 1.0)) * 4.0) * facets;
		vec2 s = q + (q.x + q.y) * 0.36602540378;
		vec2 i = floor(s);
		vec2 f = fract(s);
		float upper = step(f.x, f.y);
		vec2 c = i + mix(vec2(0.6667, 0.3333), vec2(0.3333, 0.6667), upper);
		c -= (c.x + c.y) * 0.2113248654;
		float yc = sin(c.y / (4.0 * facets));
		col = gradient(yc) * (0.94 + 0.12 * hash21(i + upper * 7.3));
	} else {
		col = gradient(y);
	}
	vec3 sun = normalize(orb_dir);
	float toward = dot(d, sun);
	col += halo_col * halo * pow(max(toward, 0.0), halo_power);
	if (stars > 0.0 && y > 0.0) {
		vec3 cell = floor(d * 70.0);
		float h = hash31(cell);
		vec3 centre = (cell + 0.5 + (vec3(hash31(cell + 3.0), hash31(cell + 5.0), hash31(cell + 9.0)) - 0.5) * 0.6) / 70.0;
		float spot = smoothstep(0.0022 * (0.4 + h), 0.0, length(d - normalize(centre)));
		col += vec3(1.0, 0.95, 0.8) * spot * step(1.0 - stars, h) * smoothstep(0.0, 0.2, y) * 1.6;
	}
	vec2 p = d.xz / (max(y, 0.0) + 0.16) * cloud_scale;
	float fade = smoothstep(0.0, 0.1, y);
	if (clouds == 1) {
		vec3 q = vec3(d.x * 3.2, y * 10.0, d.z * 3.2) * cloud_scale;
		float n = fbm3(q + vec3(3.0, 1.0, 7.0));
		float bank = cover + abs(y - 0.15) * 0.9 + (noise3(q * 6.0) - 0.5) * 0.05;
		float m = smoothstep(bank, bank + 0.03, n);
		float lift = clamp((n - fbm3(q + vec3(3.0, 1.0, 7.0) + vec3(sun.x, sun.y * 2.0, sun.z) * 0.28)) * 5.0 + 0.5, 0.0, 1.0);
		lift = smoothstep(0.3, 0.7, lift + (noise3(q * 4.0) - 0.5) * 0.25);
		col = mix(col, mix(cloud_dark, cloud_lit, lift), m * fade);
	} else if (clouds == 2) {
		float n = fbm2(vec2(p.x * 0.22 + 4.0, y * 16.0));
		float m = smoothstep(cover, cover + 0.02, n) * smoothstep(0.015, 0.06, y) * smoothstep(0.75, 0.3, y);
		float two = step(0.5, fbm2(vec2(p.x * 0.3, y * 30.0 + 9.0)));
		col = mix(col, mix(cloud_dark, cloud_lit, two), m);
	} else if (clouds == 3) {
		float n = fbm2(vec2(p.x * 0.3, p.y * 0.9) + fbm2(p * 0.5) * 1.3);
		vec3 fire = mix(cloud_dark, cloud_lit, smoothstep(0.35, 0.62, n));
		fire = mix(fire, halo_col, smoothstep(0.62, 0.8, n));
		col = mix(col, fire, smoothstep(cover - 0.25, cover + 0.1, n) * fade);
	}
	if (orb_size > 0.0) {
		float disc = smoothstep(orb_size, orb_size * 0.85, acos(clamp(toward, -1.0, 1.0)));
		col = mix(col, orb_col * orb_gain, disc);
	}
	if (dab_freq > 0.0) {
		vec2 w = d.xz / (abs(y) + 0.3);
		float s;
		float t;
		if (flow == 0) {
			s = (fbm2(w * 0.7) * 3.4 + w.y * 0.25) * dab_freq;
			t = (w.x * 1.3 + fbm2(w * 0.7 + vec2(9.0, 2.0)) * 3.0) / dab_len;
		} else if (flow == 1) {
			s = (w.x * 0.5 + y * 2.2 + (noise2(w * 1.5) - 0.5) * 0.25) * dab_freq;
			t = (w.x * 0.9 - y * 1.1) / dab_len;
		} else {
			s = (y * 5.0 + fbm2(vec2(w.x * 0.5, y * 2.0)) * 1.6) * dab_freq;
			t = (w.x + w.y * 0.3) / dab_len;
		}
		col = daub(col, dab(s, t), dab_val, dab_hue, fleck, fleck_a, fleck_b, dab_gap, under_col, dab_body);
	}
	COLOR = mix(below, col, smoothstep(-0.03, 0.0, y));
}
