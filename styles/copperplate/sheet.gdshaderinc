// The sheet the copperplate style prints on and its two inks, in linear light, for everything that draws on the
// finished print: cream laid paper with its chain lines, fibres and foxing, darkening a little toward the edge
// of the plate.

const vec3 PAPER = vec3(0.863, 0.784, 0.611);
const vec3 INK = vec3(0.011, 0.008, 0.006);
const vec3 WASH = vec3(0.25, 0.89, 0.42);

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

// The bare sheet at a pixel `frag`, `uv` across the view.
vec3 sheet(vec2 frag, vec2 uv) {
	float fibre = noise2(frag * 0.9) * 0.5 + noise2(frag * vec2(0.08, 0.5)) * 0.5;
	float laid = 0.5 + 0.5 * sin(frag.y * 1.2566) + 1.5 * step(0.985, fract(frag.x / 130.0));
	float edge = smoothstep(0.45, 1.0, length((uv - 0.5) * vec2(1.9, 1.7)));
	return PAPER * (1.0 - 0.07 * fibre - 0.03 * laid - 0.07 * fbm(uv * vec2(5.0, 3.0)) - 0.10 * edge);
}

// The black ink at a pixel, which bites unevenly.
vec3 black(vec2 frag) {
	return INK * (1.0 + 2.5 * noise2(frag * 0.7) * noise2(frag * 0.13));
}

// Lines `share` of the way to their neighbours where `near` says how near a line is (ink.gdshaderinc's green
// and blue), 0 to 1 of ink.
float cut(float near, float share) {
	float soft = clamp(fwidth(near) * 0.75, 0.03, 0.45);
	return 1.0 - smoothstep(share - soft, share + soft, near);
}
