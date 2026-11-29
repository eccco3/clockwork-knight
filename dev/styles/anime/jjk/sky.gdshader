// A night sky painted as the show's background art paints one: indigo deepening overhead, a teal haze under the
// moon and a red glow low on the far side, as from a town burning beyond the hills; banks of cloud in flat tones
// with dabbed edges, lit cold along the side that faces the moon and red from below over the glow; the moon's
// disc and halo; a few stars in the gaps; and three ranges of cedar-crested hills fading into the haze. All of it
// is drawn by the view's direction, so it stands still as the camera turns. `daub` is jjk.gd's brush: dabs in
// red, tooth in green, soft blotches in blue.
shader_type sky;

uniform sampler2D daub : repeat_enable, filter_linear_mipmap;
uniform vec3 moon = vec3(0.4, 0.7, 0.6);
uniform vec3 ember = vec3(-0.4, 0.15, -0.9);
uniform vec3 zenith : source_color = vec3(0.012, 0.016, 0.060);
uniform vec3 middle : source_color = vec3(0.035, 0.070, 0.170);
uniform vec3 haze : source_color = vec3(0.110, 0.250, 0.330);
uniform vec3 glow : source_color = vec3(0.560, 0.080, 0.120);
uniform vec3 glow_low : source_color = vec3(0.900, 0.300, 0.180);
uniform vec3 cloud_dark : source_color = vec3(0.030, 0.045, 0.110);
uniform vec3 cloud_mid : source_color = vec3(0.080, 0.120, 0.230);
uniform vec3 cloud_lit : source_color = vec3(0.520, 0.760, 0.860);
uniform vec3 cloud_red : source_color = vec3(0.620, 0.120, 0.170);
uniform vec3 disc : source_color = vec3(0.94, 1.0, 0.96);
uniform vec3 ridge_far : source_color = vec3(0.070, 0.150, 0.220);
uniform vec3 ridge_near : source_color = vec3(0.012, 0.025, 0.050);
uniform float cover = 0.5;

// The brush read with cubic smoothing, so the edges cut from it stay smooth however far it is stretched.
vec4 weights(float v) {
	vec4 n = vec4(1.0, 2.0, 3.0, 4.0) - v;
	vec4 s = n * n * n;
	float y = s.y - 4.0 * s.x;
	float z = s.z - 4.0 * s.y + 6.0 * s.x;
	return vec4(s.x, y, z, 6.0 - s.x - y - z) / 6.0;
}

float smooth_blotch(vec2 uv) {
	vec2 size = vec2(textureSize(daub, 0));
	uv = uv * size - 0.5;
	vec2 f = fract(uv);
	uv -= f;
	vec4 xc = weights(f.x);
	vec4 yc = weights(f.y);
	vec4 s = vec4(xc.xz + xc.yw, yc.xz + yc.yw);
	vec4 at = (uv.xxyy + vec2(-0.5, 1.5).xyxy + vec4(xc.yw, yc.yw) / s) / size.xxyy;
	float a = textureLod(daub, at.xz, 0.0).b;
	float b = textureLod(daub, at.yz, 0.0).b;
	float c = textureLod(daub, at.xw, 0.0).b;
	float d = textureLod(daub, at.yw, 0.0).b;
	float sx = s.x / (s.x + s.y);
	return mix(mix(d, c, sx), mix(b, a, sx), s.z / (s.z + s.w));
}

float bank(vec2 at) {
	return smooth_blotch(at * 0.11) * 0.62 + smooth_blotch(at * 0.37 + vec2(0.31, 0.17)) * 0.38;
}

void sky() {
	vec3 way = normalize(EYEDIR);
	float up = way.y;
	float round_ = atan(way.x, way.z);
	vec2 chart = vec2(round_ * 2.5, up * 9.0);
	float tooth = texture(daub, chart * 0.9).g;
	float toward_glow = pow(max(dot(normalize(way.xz + vec2(0.0001)), normalize(ember.xz)), 0.0), 2.0);
	float toward_moon = max(dot(normalize(way.xz + vec2(0.0001)), normalize(moon.xz)), 0.0);

	vec3 low = mix(haze, mix(glow, glow_low, smoothstep(0.12, 0.0, up)), toward_glow);
	vec3 paint = mix(low, middle, smoothstep(-0.02, 0.30 + 0.12 * toward_glow, up));
	paint = mix(paint, zenith, smoothstep(0.25, 0.9, up));
	// level strokes of the brush laid across the open sky
	paint *= 0.9 + 0.2 * texture(daub, vec2(round_ * 0.6, up * 5.0)).r;

	float star = texture(daub, chart * 3.1).g * texture(daub, chart * 5.3 + 0.4).g;
	paint += vec3(0.75, 0.9, 1.0) * smoothstep(0.80, 0.84, star) * smoothstep(0.25, 0.55, up) * 1.6 * (1.0 - toward_glow);

	float turn = dot(way, moon);
	paint += disc * 0.30 * pow(max(turn, 0.0), 24.0) + haze * 0.5 * pow(max(turn, 0.0), 5.0);
	float on_disc = smoothstep(0.99880, 0.99900, turn);
	paint = mix(paint, disc * 3.0, on_disc);

	// cloud banks on a layer overhead, squeezed toward the horizon
	vec2 over = way.xz / (max(up, 0.0) + 0.2) * vec2(1.0, 2.2);
	float body = bank(over) + (tooth - 0.5) * 0.025;
	vec2 lee = normalize(moon.xz + vec2(0.0001)) * 0.09;
	float cut = 1.0 - cover + 0.14 * smoothstep(0.5, 0.0, up);
	float shape = smoothstep(cut - 0.005, cut + 0.005, body);
	float lit = smoothstep(-0.004, 0.004, (body - bank(over + lee)) - 0.012) * smoothstep(cut + 0.11, cut, body);
	float under = smoothstep(-0.004, 0.004, (bank(over - vec2(0.0, 0.08)) - body) - 0.01);
	float deep = smoothstep(cut + 0.07, cut + 0.085, body);
	vec3 cloud = mix(cloud_mid, cloud_dark, deep);
	cloud = mix(cloud, cloud_red, under * toward_glow * smoothstep(0.6, 0.05, up));
	cloud = mix(cloud, cloud_lit * (0.6 + 0.7 * toward_moon), lit * (1.0 - toward_glow * 0.7));
	cloud = mix(cloud, low * 0.8, smoothstep(0.2, 0.0, up) * 0.7);
	float veil = shape * smoothstep(-0.01, 0.05, up);
	paint = mix(paint, cloud, veil * (1.0 - on_disc * 0.4));

	// three ranges, the nearest serrated with cedars, all fading into the haze or the glow behind them
	for (int k = 0; k < 3; k++) {
		float f = float(k);
		float crest = 0.10 - f * 0.034 + (texture(daub, vec2(round_ * (0.10 + 0.07 * f) + f * 0.37, 0.3 + f * 0.21)).b - 0.5) * (0.17 - f * 0.03)
			+ (texture(daub, vec2(round_ * (0.9 + f), 0.7)).b - 0.5) * 0.022;
		float trees = (abs(fract(round_ * (70.0 + 55.0 * f) + tooth * 0.6) - 0.5) - 0.25) * (0.004 + 0.005 * f) * smoothstep(0.5, 1.5, f + 0.6);
		float inside = smoothstep(0.0015, -0.0015, up - crest - trees);
		vec3 range = mix(ridge_far, ridge_near, f * 0.5);
		range = mix(range, low * 0.55, smoothstep(crest, crest - 0.08, up) * (0.8 - 0.25 * f));
		range = mix(range, glow * 0.35, toward_glow * (0.6 - 0.25 * f) * smoothstep(crest - 0.05, crest, up));
		range *= 0.9 + 0.2 * texture(daub, vec2(round_ * 3.0, up * 26.0)).r;
		paint = mix(paint, range, inside);
	}
	// embers of the far town along the glow's foot
	float town = smoothstep(0.86, 0.9, texture(daub, vec2(round_ * 8.0, up * 60.0)).g) * smoothstep(0.035, 0.0, abs(up - 0.012)) * toward_glow;
	paint += glow_low * town * 2.5;
	COLOR = paint;
}
