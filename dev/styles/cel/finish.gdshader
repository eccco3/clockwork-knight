shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, depth_draw_never, fog_disabled, shadows_disabled;
// Over a cel picture: the sky behind it, the air in front of it and, with `line` above zero, ink lines.
// Between `air` metres the picture fades into `haze`, or with `misty` into `mist`.
// The sky runs from `haze` at the horizon through `horizon` to `zenith`, cut into `steps` flat bands if asked,
// with a sun or moon disc and its halo. clouds 1 is flat-bottomed puffs in rows, 2 hard-edged cumulus on a
// layer overhead, 3 long streaks, soft unless the sky is in steps. `dots` prints comic dots, larger towards the horizon; `stars` pricks
// the sky; `hills` raises scalloped far hills. Everything in the sky is drawn by view direction, so it holds
// still as the camera turns.
// Lines are `line` pixels at 1080p: where depth breaks, and where the normal turns by `crease`. `wobble`
// swells and thins them by noise read at the surface under them, so the weight stays put on the figures.
// Last comes the grade: `saturation` and `contrast` about mid grey, a `cast` multiplied in, a `toe` colour lifted
// into the darks, a `vignette` darkening the corners and film `grain` redrawn 24 times a second.

uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D normals : hint_normal_roughness_texture, filter_nearest, repeat_disable;

uniform vec3 zenith : source_color = vec3(0.2, 0.4, 0.9);
uniform vec3 horizon : source_color = vec3(0.6, 0.8, 1.0);
uniform vec3 haze : source_color = vec3(0.8, 0.9, 1.0);
uniform float steps = 0.0;
uniform vec3 sunward = vec3(0.0, 0.3, -1.0);
uniform vec3 disc : source_color = vec3(1.0);
uniform float disc_size = 0.0;
uniform vec3 halo : source_color = vec3(0.0);
uniform float halo_size = 0.5;
uniform int clouds = 0;
uniform vec3 cloud_lit : source_color = vec3(1.0);
uniform vec3 cloud_shade : source_color = vec3(0.8);
uniform float cover = 0.45;
uniform float dots = 0.0;
uniform vec3 dot_ink : source_color = vec3(0.0);
uniform float stars = 0.0;
uniform float hills = 0.0;
uniform vec3 hill_near : source_color = vec3(0.3, 0.6, 0.3);
uniform vec3 hill_far : source_color = vec3(0.5, 0.7, 0.6);
uniform vec2 air = vec2(100000.0, 200000.0);
uniform vec3 mist : source_color = vec3(0.5);
uniform float misty = 0.0;
uniform float line = 0.0;
uniform vec3 ink : source_color = vec3(0.03);
uniform float crease = 0.0;
uniform float wobble = 0.0;
uniform float saturation = 1.0;
uniform float contrast = 1.0;
uniform vec3 cast : source_color = vec3(1.0);
uniform vec3 toe : source_color = vec3(0.0);
uniform float vignette = 0.0;
uniform float grain = 0.0;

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
	return noise2(p) * 0.55 + noise2(p * 2.1 + 7.0) * 0.3 + noise2(p * 4.3 + 3.0) * 0.15;
}

// How far above a row of puffs' flat base their scalloped tops reach at bearing a.
float puff(float a, float row) {
	float there = smoothstep(1.0 - cover, 1.0 - cover + 0.2, noise2(vec2(a * 2.2 + row * 13.0, row * 5.0)));
	float bumps = abs(sin(a * 17.0 + row * 2.0)) * 0.6 + abs(sin(a * 41.0 + row)) * 0.4;
	return there * (0.02 + 0.035 * bumps);
}

vec3 sky(vec3 dir) {
	float e = asin(clamp(dir.y, -1.0, 1.0));
	float a = atan(dir.x, dir.z);
	vec3 s = normalize(sunward);
	float up = clamp(e / 1.2, 0.0, 1.0);
	if (steps > 0.0) {
		up = floor(up * steps + 0.5) / steps;
	}
	vec3 col = mix(mix(haze, horizon, smoothstep(0.0, 0.22, up)), zenith, smoothstep(0.15, 0.9, up));
	float off = acos(clamp(dot(dir, s), -1.0, 1.0));
	col += halo * (steps > 0.0 ? floor((1.0 - smoothstep(0.0, halo_size, off)) * 4.0) / 4.0
		: pow(1.0 - smoothstep(0.0, halo_size, off), 2.0));
	if (stars > 0.0) {
		vec2 cell = floor(vec2(a, e) * 90.0);
		vec2 in_cell = fract(vec2(a, e) * 90.0) - 0.5 - (vec2(hash2(cell), hash2(cell + 5.0)) - 0.5) * 0.7;
		col += vec3(stars) * step(length(in_cell), 0.07) * step(0.8, hash2(cell + 11.0)) * smoothstep(0.05, 0.3, e);
	}
	if (dots > 0.0) {
		vec2 grid = vec2(a + e * 0.5, e * 0.866) * dots;
		float r = 0.48 * (1.0 - smoothstep(0.0, 0.75, e));
		col = mix(col, dot_ink, step(length(fract(grid) - 0.5), r) * 0.55);
	}
	col = mix(col, disc, step(off, disc_size));
	if (clouds == 1) {
		for (int row = 0; row < 3; row++) {
			float base = 0.1 + float(row) * 0.1;
			float top = puff(a, float(row)) * (1.0 + float(row) * 0.6);
			if (e > base && e < base + top) {
				col = (e - base < top * 0.3 ? cloud_shade : cloud_lit);
			}
		}
	} else if (clouds == 2 && dir.y > 0.0) {
		vec2 p = dir.xz / (dir.y + 0.12) * 1.3;
		float n = fbm(p);
		float lean = fbm(p + s.xz * 0.12);
		float there = step(1.0 - cover, n) * smoothstep(0.03, 0.14, dir.y);
		col = mix(col, (lean > n + 0.012 ? cloud_lit : cloud_shade), there);
	} else if (clouds == 3) {
		float n = fbm(vec2(a * 1.6, e * 30.0));
		float there = smoothstep(1.0 - cover, 1.0 - cover + 0.18, n) * smoothstep(0.02, 0.1, e) * smoothstep(0.75, 0.3, e);
		float near_sun = smoothstep(0.5, 0.0, off);
		col = mix(col, mix(cloud_shade, cloud_lit, steps > 0.0 ? step(0.5, near_sun) : near_sun),
			steps > 0.0 ? step(0.35, there) : there);
	}
	if (hills > 0.0) {
		for (int k = 1; k >= 0; k--) {
			float f = 7.0 + float(k) * 6.0;
			float top = hills * (0.45 + 0.55 * float(k)) * (0.35 + 0.65 * abs(sin(a * f + float(k) * 1.9))
				* (0.6 + 0.4 * sin(a * 3.0 + float(k))));
			if (e < top) {
				col = (k == 0 ? hill_near : hill_far);
			}
		}
	}
	return col;
}

float inked(vec2 uv, vec2 r, float raw, vec3 n0) {
	float gap = 0.0;
	float bend = 0.0;
	vec2 taps[4] = { vec2(1.0, 0.0), vec2(0.0, 1.0), vec2(0.7, 0.7), vec2(0.7, -0.7) };
	for (int i = 0; i < 4; i++) {
		vec2 o = taps[i] * r;
		float ra = texture(depth, uv + o).r;
		float rb = texture(depth, uv - o).r;
		gap = max(gap, abs(ra + rb - 2.0 * raw) / max(raw, max(ra, rb)));
		if (crease > 0.0 && min(raw, min(ra, rb)) > 0.000001) {
			bend = max(bend, 1.0 - min(dot(n0, texture(normals, uv + o).xyz * 2.0 - 1.0),
				dot(n0, texture(normals, uv - o).xyz * 2.0 - 1.0)));
		}
	}
	return max(smoothstep(0.03, 0.08, gap), smoothstep(0.25, 0.5, bend) * crease);
}

void fragment() {
	vec2 px = 1.0 / VIEWPORT_SIZE;
	vec3 col = texture(screen, SCREEN_UV).rgb;
	float raw = texture(depth, SCREEN_UV).r;
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, 1.0, 1.0);
	vec3 ray = normalize(v.xyz / v.w);
	vec3 dir = normalize((INV_VIEW_MATRIX * vec4(ray, 0.0)).xyz);
	if (raw < 0.000001) {
		col = sky(dir);
	} else {
		vec4 at = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, raw, 1.0);
		col = mix(col, mix(haze, mist, misty), smoothstep(air.x, air.y, -at.z / at.w));
	}
	if (line > 0.0) {
		float reach = line * VIEWPORT_SIZE.y / 1080.0;
		float nearest = raw;
		vec2 where = SCREEN_UV;
		for (int i = 0; i < 4; i++) {
			vec2 uv = SCREEN_UV + vec2(i < 2 ? 1.0 : 0.0, i < 2 ? 0.0 : 1.0) * (i % 2 == 0 ? 1.0 : -1.0) * px * reach * 1.5;
			float r = texture(depth, uv).r;
			if (r > nearest) {
				nearest = r;
				where = uv;
			}
		}
		vec4 at = INV_PROJECTION_MATRIX * vec4(where * 2.0 - 1.0, nearest, 1.0);
		vec3 p = (INV_VIEW_MATRIX * vec4(at.xyz / at.w, 1.0)).xyz;
		float far = -at.z / at.w;
		float weight = 1.0 + wobble * (noise2(p.xz * 2.3 + p.y * 3.1) + noise2(p.xy * 5.9 + p.z * 4.3) - 1.0) * 1.6;
		weight *= mix(1.0, 0.5, smoothstep(12.0, 60.0, far));
		float drawn = inked(SCREEN_UV, px * reach * max(weight, 0.25), raw, texture(normals, SCREEN_UV).xyz * 2.0 - 1.0);
		col = mix(col, ink, drawn);
	}
	float luma = dot(col, vec3(0.2126, 0.7152, 0.0722));
	col = max((mix(vec3(luma), col, saturation) - 0.18) * contrast + 0.18, vec3(0.0)) * cast;
	col += toe * (1.0 - clamp(luma * 3.0, 0.0, 1.0));
	col *= 1.0 - vignette * smoothstep(0.3, 0.78, length(SCREEN_UV - 0.5));
	vec2 cell = FRAGCOORD.xy + floor(TIME * 24.0) * vec2(37.0, 17.0);
	col += (hash2(cell) + hash2(cell * 0.5 + 91.0) - 1.0) * grain * mix(0.2, 1.0, clamp(luma, 0.0, 1.0));
	ALBEDO = col;
}
