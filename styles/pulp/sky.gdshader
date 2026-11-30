// Pulp's sky: a comic page's sky at sundown, printed. Flat bands climb from a pale gold horizon through orange and
// red to plum overhead, lifted round the sun; toward its top each band is printed with dots of the next, larger as
// they climb, so the sky ramps in halftone. Long flat streaks of purple cloud are lit gold from beneath near the
// sun; a great pale sun stands low in a ring of dots; two ranges of mesas stand flat against it, the nearer inked.
// Below the horizon the plain runs on in the ground's far colour. All of it is laid by direction, so it holds
// still as the view turns.
shader_type sky;

uniform sampler2D print : repeat_enable, filter_linear_mipmap;
uniform vec3 sun = vec3(0.0, 0.37, 0.93);
// The sun as it is drawn: degrees above the horizon, and its radius in degrees.
uniform float sun_drawn = 10.0;
uniform float sun_size = 4.6;
uniform vec3 orb : source_color = vec3(1.0, 0.98, 0.86);
uniform vec3 band_0 : source_color = vec3(1.0, 0.88, 0.55);
uniform vec3 band_1 : source_color = vec3(1.0, 0.70, 0.25);
uniform vec3 band_2 : source_color = vec3(0.95, 0.48, 0.17);
uniform vec3 band_3 : source_color = vec3(0.89, 0.27, 0.17);
uniform vec3 band_4 : source_color = vec3(0.69, 0.14, 0.24);
uniform vec3 band_5 : source_color = vec3(0.42, 0.13, 0.32);
uniform vec3 band_6 : source_color = vec3(0.23, 0.11, 0.36);
// Degrees above the horizon where bands 0 to 5 end; the sun lifts them by up to `lifted` degrees.
uniform vec3 tops_low = vec3(3.0, 7.0, 13.0);
uniform vec3 tops_high = vec3(21.0, 32.0, 48.0);
uniform float lifted = 3.0;
// Dots to the radian, and the share of a band's top that they cover.
uniform float dots = 72.0;
uniform float dotted = 0.55;
uniform vec3 cloud : source_color = vec3(0.29, 0.12, 0.31);
uniform vec3 cloud_lit : source_color = vec3(1.0, 0.82, 0.48);
uniform float cover = 0.6;
uniform vec3 mesa_near : source_color = vec3(0.30, 0.10, 0.22);
uniform vec3 mesa_far : source_color = vec3(0.60, 0.22, 0.30);
uniform vec3 plain : source_color = vec3(0.86, 0.62, 0.30);
uniform vec3 ink : source_color = vec3(0.043, 0.039, 0.063);

float hash2(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

// How far `p` lies from the nearest dot of a hexagonal grid one unit apart.
float to_dot(vec2 p) {
	vec2 r = vec2(1.0, 1.7320508);
	vec2 a = mod(p, r) - r * 0.5;
	vec2 b = mod(p - r * 0.5, r) - r * 0.5;
	return min(length(a), length(b));
}

vec3 band(int k) {
	return k <= 0 ? band_0 : k == 1 ? band_1 : k == 2 ? band_2 : k == 3 ? band_3 : k == 4 ? band_4 : k == 5 ? band_5 : band_6;
}

float top_of(int k) {
	return k <= 0 ? tops_low.x : k == 1 ? tops_low.y : k == 2 ? tops_low.z : k == 3 ? tops_high.x : k == 4 ? tops_high.y
		: k == 5 ? tops_high.z : 95.0;
}

// The skyline of a range of `count` places round the horizon, some holding a flat-topped mesa up to `tall`
// degrees high, as a function of the turn round the horizon `x` (0 to 1).
float range(float x, float count, float seed, float tall) {
	float u = x * count;
	float cell = floor(u);
	float h = 0.0;
	for (int k = -1; k <= 1; k++) {
		float c = cell + float(k);
		vec2 key = vec2(mod(c, count), seed);
		if (hash2(key) < 0.62) {
			float centre = c + 0.5 + (hash2(key + 1.3) - 0.5) * 0.5;
			float half_w = 0.18 + 0.5 * hash2(key + 2.7);
			float top = tall * (0.4 + 0.6 * hash2(key + 4.1));
			float off = abs(u - centre);
			float sides = 0.05 + 0.12 * hash2(key + 6.6);
			float stands = clamp((half_w - off) / sides, 0.0, 1.0);
			float stepped = off < half_w * (0.3 + 0.4 * hash2(key + 8.2)) ? 1.0 : 0.72 + 0.16 * hash2(key + 9.9);
			h = max(h, top * stepped * stands);
		}
	}
	return h;
}

void sky() {
	vec3 d = normalize(EYEDIR);
	float e = degrees(asin(clamp(d.y, -1.0, 1.0)));
	float a = atan(d.x, d.z);
	float x = a / TAU + 0.5;
	vec3 s = normalize(sun);
	float bearing = atan(s.x, s.z);
	float off = abs(mod(a - bearing + PI, TAU) - PI);

	float h = e - lifted * exp(-off * off * 1.6) * (1.0 - smoothstep(10.0, 40.0, e));
	int k = 0;
	for (int i = 0; i < 6; i++) {
		k += h > top_of(i) ? 1 : 0;
	}
	float bottom = k == 0 ? -1.0 : top_of(k - 1);
	float up = clamp((h - bottom) / (top_of(k) - bottom), 0.0, 1.0);
	vec3 col = band(k);
	vec2 grid = vec2(x * round(dots * TAU), radians(e) * dots);
	float apart = to_dot(grid);
	float w = max(fwidth(apart), 0.02);
	float r = 0.53 * sqrt(dotted * smoothstep(0.15, 1.0, up));
	col = mix(col, band(k + 1), (1.0 - smoothstep(r - w, r + w, apart)) * step(0.03, r));

	float lifts = radians(sun_drawn);
	vec3 centre = vec3(sin(bearing) * cos(lifts), sin(lifts), cos(bearing) * cos(lifts));
	float from_sun = degrees(acos(clamp(dot(d, centre), -1.0, 1.0)));
	float glow = 0.53 * sqrt(0.8 * (1.0 - smoothstep(sun_size * 1.15, sun_size * 2.7, from_sun)));
	col = mix(col, orb, (1.0 - smoothstep(glow - w, glow + w, apart)) * step(0.03, glow));
	float ws = fwidth(from_sun);
	col = mix(col, orb, 1.0 - smoothstep(sun_size - ws, sun_size + ws, from_sun));

	float streak = texture(print, vec2(x * 2.0, e * 0.085)).b * 0.75 + texture(print, vec2(x * 9.0, e * 0.21)).b * 0.25;
	float beneath = texture(print, vec2(x * 2.0, (e - 1.1) * 0.085)).b * 0.75 + texture(print, vec2(x * 9.0, (e - 1.1) * 0.21)).b * 0.25;
	float held = cover + abs(e - 16.0) * 0.012;
	float wc = max(fwidth(streak), 0.002);
	float cloudy = smoothstep(held - wc, held + wc, streak) * smoothstep(4.5, 6.5, e);
	float lip = (1.0 - smoothstep(held - wc, held + wc, beneath)) * (1.0 - smoothstep(0.5, 1.3, off));
	col = mix(col, mix(cloud, cloud_lit, lip), cloudy);

	float far_line = e - range(x, 37.0, 5.0, 2.0);
	float wf = max(fwidth(far_line), 0.001);
	col = mix(col, mesa_far, 1.0 - smoothstep(-wf, wf, far_line));
	float near_line = e - range(fract(x + 0.37), 23.0, 9.0, 3.6);
	float wn = max(fwidth(near_line), 0.001);
	col = mix(col, mesa_near, 1.0 - smoothstep(-wn, wn, near_line));
	col = mix(col, ink, (1.0 - smoothstep(wn * 0.6, wn * 1.8, abs(near_line))) * step(0.0, e));

	float we = max(fwidth(e), 0.001);
	col = mix(col, plain, 1.0 - smoothstep(-we, we, e));
	col = mix(col, ink, 1.0 - smoothstep(we * 0.5, we * 1.6, abs(e)));
	COLOR = col;
}
