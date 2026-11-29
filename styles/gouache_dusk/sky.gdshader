// Gouache dusk's sky: orange at the horizon through rose to deep blue overhead, brushed in long level dabs; bars
// of plum cloud lit from beneath; a pale low sun in a warm halo; and three ranges of matte hills, each paler and
// warmer than the one before it, down into the haze the ground fades to. `brush` is the paint's own texture,
// laid round the horizon, so the picture stands still.
shader_type sky;

uniform sampler2D brush : repeat_enable, filter_linear_mipmap;
uniform vec3 zenith : source_color = vec3(0.17, 0.20, 0.50);
uniform vec3 middle : source_color = vec3(0.78, 0.40, 0.52);
uniform vec3 horizon : source_color = vec3(1.0, 0.72, 0.40);
uniform vec3 haze : source_color = vec3(0.86, 0.56, 0.58);
uniform vec3 cloud_dark : source_color = vec3(0.42, 0.25, 0.50);
uniform vec3 cloud_lit : source_color = vec3(1.0, 0.56, 0.38);
uniform vec3 orb : source_color = vec3(1.0, 0.90, 0.62);
uniform vec3 halo : source_color = vec3(1.0, 0.62, 0.26);
uniform vec3 hill_far : source_color = vec3(0.74, 0.47, 0.60);
uniform vec3 hill_mid : source_color = vec3(0.50, 0.36, 0.60);
uniform vec3 hill_near : source_color = vec3(0.30, 0.27, 0.52);
uniform vec3 sun = vec3(0.0, 0.2, 1.0);
uniform float orb_size = 0.05;
uniform float cover = 0.56;

vec3 laid(vec2 at) {
	return textureLod(brush, at, 0.0).rgb;
}

float ridge(float turn, float count, float row, float tall, float base) {
	return base + tall * (laid(vec2(turn * count, row)).b * 0.7 + laid(vec2(turn * count * 3.0, row + 0.37)).b * 0.3);
}

void sky() {
	vec3 d = normalize(EYEDIR);
	float turn = atan(d.x, d.z) / TAU;
	float up = d.y / max(length(d.xz), 0.0001);
	vec3 dab = laid(vec2(turn * 5.0, up * 4.0)).rgb;
	float tooth = laid(vec2(turn * 22.0, up * 5.0)).g - 0.5;
	float h = clamp(up * 1.1 + (dab.r - 0.5) * 0.09, 0.0, 1.0);
	vec3 col = mix(mix(horizon, middle, smoothstep(0.0, 0.36, h)), zenith, smoothstep(0.26, 0.95, h));
	col *= 1.0 + (dab.r - 0.5) * 0.09;

	float toward = dot(d, normalize(sun));
	col += halo * 0.55 * pow(max(toward, 0.0), 12.0);

	float bars = laid(vec2(turn * 2.0 + 0.2, up * 3.4 + 0.1)).b * 0.75 + laid(vec2(turn * 6.0, up * 9.0)).b * 0.25;
	float under = laid(vec2(turn * 2.0 + 0.2, (up - 0.03) * 3.4 + 0.1)).b * 0.75 + laid(vec2(turn * 6.0, (up - 0.03) * 9.0)).b * 0.25;
	float held = cover + abs(up - 0.34) * 0.5;
	float cloud = smoothstep(held, held + 0.012, bars + tooth * 0.03) * smoothstep(0.05, 0.12, up);
	float lit_below = 1.0 - smoothstep(held - 0.01, held + 0.02, under + tooth * 0.04);
	col = mix(col, mix(cloud_dark, cloud_lit, lit_below * smoothstep(0.9, 0.2, up)) * (1.0 + (dab.r - 0.5) * 0.1), cloud);

	float disc = smoothstep(orb_size, orb_size * 0.9, acos(clamp(toward, -1.0, 1.0)) + tooth * 0.004);
	col = mix(col, orb, disc);

	float ragged = tooth * 0.006;
	vec3 warm = halo * 0.25 * pow(max(toward, 0.0), 6.0);
	if (up + ragged < ridge(turn, 2.0, 0.11, 0.13, 0.03)) {
		col = hill_far * (1.0 + (dab.r - 0.5) * 0.06) + warm;
	}
	if (up + ragged < ridge(turn + 0.31, 3.0, 0.47, 0.09, 0.015)) {
		col = hill_mid * (1.0 + (dab.r - 0.5) * 0.07) + warm * 0.6;
	}
	if (up + ragged < ridge(turn + 0.63, 5.0, 0.79, 0.055, 0.0)) {
		col = hill_near * (1.0 + (dab.r - 0.5) * 0.08) + warm * 0.3;
	}
	COLOR = mix(col, haze, smoothstep(0.012, -0.03, up));
}
