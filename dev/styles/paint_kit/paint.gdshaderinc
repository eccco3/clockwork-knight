// Noise and brush dabs shared by the style sketches' surface and sky shaders.

float hash11(float p) {
	p = fract(p * 0.1031);
	p *= p + 33.33;
	p *= p + p;
	return fract(p);
}

float hash21(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float hash31(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float noise2(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
		mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x), f.y);
}

float noise3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash31(i), hash31(i + vec3(1.0, 0.0, 0.0)), f.x),
			mix(hash31(i + vec3(0.0, 1.0, 0.0)), hash31(i + vec3(1.0, 1.0, 0.0)), f.x), f.y),
		mix(mix(hash31(i + vec3(0.0, 0.0, 1.0)), hash31(i + vec3(1.0, 0.0, 1.0)), f.x),
			mix(hash31(i + vec3(0.0, 1.0, 1.0)), hash31(i + vec3(1.0, 1.0, 1.0)), f.x), f.y), f.z);
}

float fbm2(vec2 p) {
	float a = 0.5;
	float s = 0.0;
	for (int i = 0; i < 4; i++) {
		s += a * noise2(p);
		p = p * 2.03 + vec2(17.3, 9.1);
		a *= 0.5;
	}
	return s / 0.9375;
}

float fbm3(vec3 p) {
	float a = 0.5;
	float s = 0.0;
	for (int i = 0; i < 3; i++) {
		s += a * noise3(p);
		p = p * 2.03 + vec3(17.3, 9.1, 4.7);
		a *= 0.5;
	}
	return s / 0.875;
}

// One brush dab of a field of them: s counts strokes across, t dabs along. Gives two numbers of the dab's own
// and how thick its paint lies here, nought at its edge.
vec3 dab(float s, float t) {
	float stripe = floor(s);
	float across = fract(s);
	t += hash11(stripe * 1.37 + 0.5) * 53.0;
	float piece = floor(t);
	float run = fract(t);
	float id = hash21(vec2(stripe, piece));
	float thick = pow(max(sin(across * PI), 0.0), 0.55) * smoothstep(0.0, 0.1, run) * smoothstep(1.0, 0.8, run);
	return vec3(id, hash11(id * 91.7 + 3.1), thick);
}

// Lays a dab over a colour: its own shade and hue, flecks of two other colours, the underpainting showing
// between dabs, and the paint's body.
vec3 daub(vec3 col, vec3 d, float val, float hue, float fleck, vec3 fleck_a, vec3 fleck_b, float gap, vec3 under,
		float body) {
	col *= 1.0 + (d.y - 0.5) * 2.0 * val;
	float lum = dot(col, vec3(0.3, 0.55, 0.15));
	col += (vec3(hash11(d.x * 7.0 + 1.0), hash11(d.x * 13.0 + 2.0), hash11(d.x * 29.0 + 3.0)) - 0.5) * hue * (lum + 0.05);
	col = mix(col, fleck_a, step(d.x, fleck * 0.5) * 0.75);
	col = mix(col, fleck_b, step(1.0 - fleck * 0.5, d.x) * 0.75);
	col = mix(col, under, gap * (1.0 - smoothstep(0.0, 0.45, d.z)));
	return max(col * (1.0 - body * 0.5 + body * d.z), vec3(0.0));
}
