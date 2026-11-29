// Crystal dawn's sky: a gradient from peach at the horizon through lilac to blue overhead, cut into flat facets,
// behind two ranges of faceted peaks whose sides toward `sun` are warm. Nothing in it moves, so it is drawn once
// for the light it gives.
shader_type sky;

uniform vec3 zenith : source_color = vec3(0.34, 0.47, 0.80);
uniform vec3 middle : source_color = vec3(0.74, 0.66, 0.86);
uniform vec3 horizon : source_color = vec3(1.0, 0.81, 0.72);
uniform vec3 below : source_color = vec3(1.0, 0.82, 0.74);
uniform vec3 near_peaks : source_color = vec3(0.78, 0.72, 0.88);
uniform vec3 far_peaks : source_color = vec3(0.94, 0.80, 0.82);
uniform vec3 sunlit : source_color = vec3(1.0, 0.86, 0.72);
uniform vec3 sun = vec3(0.6, 0.35, 0.7);
uniform float facets = 9.0;
uniform float energy = 1.0;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

vec3 gradient(float up) {
	return up < 0.0 ? mix(horizon, below, smoothstep(0.0, -0.1, up))
		: mix(mix(horizon, middle, smoothstep(-0.05, 0.4, up)), zenith, smoothstep(0.25, 0.85, up));
}

// The sky's facet that `dir` looks through: triangles on the faces of an octahedron.
vec3 faceted(vec3 dir) {
	vec3 side = sign(dir);
	vec3 p = abs(dir) / (abs(dir.x) + abs(dir.y) + abs(dir.z));
	vec2 at = p.xz * facets;
	vec2 cell = floor(at);
	float upper = step(1.0, fract(at.x) + fract(at.y));
	vec2 centre = (cell + mix(vec2(1.0 / 3.0), vec2(2.0 / 3.0), upper)) / facets;
	vec3 middle_of = normalize(vec3(centre.x, max(1.0 - centre.x - centre.y, 0.0), centre.y) * side);
	float tone = hash(cell + side.xz * 3.7 + side.y * 11.0 + upper * 0.37);
	return gradient(middle_of.y + (tone - 0.5) * 0.06) * mix(0.965, 1.035, hash(cell * 1.7 + upper + side.xz));
}

// A range of peaks along the horizon: how far `up` is below its ridge, and the slope's light.
vec2 peaks(float turn, float up, float count, float tall, float seed) {
	float at = turn * count;
	float k = floor(at);
	float a = mix(0.25, 1.0, hash(vec2(k, seed))) * (mod(k, 2.0) < 0.5 ? 1.0 : 0.42);
	float b = mix(0.25, 1.0, hash(vec2(mod(k + 1.0, count), seed))) * (mod(k + 1.0, 2.0) < 0.5 ? 1.0 : 0.42);
	float ridge = mix(a, b, fract(at)) * tall;
	float along = (turn + 0.5 / count) * 6.2832;
	float lit = dot(normalize(vec3(sin(along), 0.0, cos(along)) * sign(a - b) + vec3(0.0, 0.5, 0.0)), sun);
	return vec2(ridge - up, lit);
}

void sky() {
	vec3 colour = faceted(EYEDIR);
	float turn = fract(atan(EYEDIR.x, EYEDIR.z) / 6.2832);
	float up = EYEDIR.y / max(length(EYEDIR.xz), 0.0001);
	vec2 far = peaks(turn, up, 18.0, 0.21, 3.0);
	vec2 near = peaks(fract(turn + 0.021), up, 26.0, 0.11, 8.0);
	if (far.x > 0.0) {
		colour = mix(far_peaks, sunlit, smoothstep(-0.1, 0.7, far.y) * 0.55);
	}
	if (near.x > 0.0) {
		colour = mix(near_peaks, sunlit, smoothstep(-0.1, 0.7, near.y) * 0.4);
	}
	colour = mix(colour, below, smoothstep(0.1, -0.01, up) * 0.85);
	COLOR = colour * energy;
}
