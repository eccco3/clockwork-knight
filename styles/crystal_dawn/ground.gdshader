// Crystal dawn's ground: the scene's own smooth ground, shaded as big flat triangles. `lattice` holds a ragged
// triangular grid laid over the land: texel (i, j) is a corner, its x and z in the world, its height there and a
// random number. A point finds its triangle by walking from the one an even grid would put it in, and takes that
// triangle's plane for its normal and one flat colour, blended over a pixel into its neighbour's at their edge.
shader_type spatial;
render_mode world_vertex_coords, specular_disabled;

uniform sampler2D lattice : filter_nearest, repeat_disable;
uniform vec2 origin;
uniform float cell = 2.8;
uniform vec3 tone_a : source_color = vec3(0.47, 0.76, 0.60);
uniform vec3 tone_b : source_color = vec3(0.55, 0.80, 0.60);
uniform vec3 tone_c : source_color = vec3(0.42, 0.71, 0.63);
uniform vec3 high : source_color = vec3(0.78, 0.87, 0.56);
uniform vec3 bare : source_color = vec3(0.90, 0.86, 0.62);
// Heights between which the land warms toward `high`, and the share of facets left `bare`.
uniform vec2 rises = vec2(1.0, 6.0);
uniform float bares = 0.03;

varying vec3 world;

void vertex() {
	world = VERTEX;
}

vec3 colour(vec3 a, vec3 b, vec3 c, float tone) {
	vec3 flat_tone = tone < 0.4 ? tone_a : tone < 0.72 ? tone_b : tone_c;
	float up = smoothstep(rises.x, rises.y, (a.y + b.y + c.y) / 3.0 + (tone - 0.5) * 1.5);
	vec3 grown = mix(flat_tone, high, up * 0.75);
	return mix(grown, bare, step(1.0 - bares, fract(tone * 17.0))) * mix(0.95, 1.05, fract(tone * 53.0));
}

vec3 plane(vec3 a, vec3 b, vec3 c) {
	vec3 n = normalize(cross(b - a, c - a));
	return n.y < 0.0 ? -n : n;
}

void fragment() {
	float v = (world.z - origin.y) / (cell * 0.866);
	float u = (world.x - origin.x) / cell - 0.5 * v;
	ivec2 at = ivec2(floor(vec2(u, v)));
	bool upper = fract(u) + fract(v) > 1.0;
	ivec2 most = textureSize(lattice, 0) - 2;
	vec4 a, b, c;
	vec3 w;
	for (int k = 0; k < 8; k++) {
		at = clamp(at, ivec2(0), most);
		a = texelFetch(lattice, upper ? at + ivec2(1, 1) : at, 0);
		b = texelFetch(lattice, at + (upper ? ivec2(0, 1) : ivec2(1, 0)), 0);
		c = texelFetch(lattice, at + (upper ? ivec2(1, 0) : ivec2(0, 1)), 0);
		vec2 e0 = b.xz - a.xz, e1 = c.xz - a.xz, e2 = world.xz - a.xz;
		float area = e0.x * e1.y - e0.y * e1.x;
		w.y = (e2.x * e1.y - e2.y * e1.x) / area;
		w.z = (e0.x * e2.y - e0.y * e2.x) / area;
		w.x = 1.0 - w.y - w.z;
		if (min(w.x, min(w.y, w.z)) >= 0.0) {
			break;
		}
		int step_ = upper ? 1 : -1;
		if (w.y < w.x && w.y <= w.z) {
			at.x += step_;
		} else if (w.z < w.x) {
			at.y += step_;
		}
		upper = !upper;
	}
	// the neighbour across the nearest edge shares two corners and brings a third
	ivec2 third;
	vec4 p, q;
	float near;
	if (w.x <= w.y && w.x <= w.z) {
		third = upper ? at : at + ivec2(1, 1);
		p = b; q = c; near = w.x;
	} else if (w.y <= w.z) {
		third = at + (upper ? ivec2(2, 0) : ivec2(-1, 1));
		p = a; q = c; near = w.y;
	} else {
		third = at + (upper ? ivec2(0, 2) : ivec2(1, -1));
		p = a; q = b; near = w.z;
	}
	vec4 r = texelFetch(lattice, clamp(third, ivec2(0), most + 1), 0);
	float own = 0.5 + 0.5 * clamp(near / max(fwidth(near), 1e-6), 0.0, 1.0);
	vec3 a3 = vec3(a.x, a.y, a.z), b3 = vec3(b.x, b.y, b.z), c3 = vec3(c.x, c.y, c.z);
	vec3 p3 = vec3(p.x, p.y, p.z), q3 = vec3(q.x, q.y, q.z), r3 = vec3(r.x, r.y, r.z);
	float tone = fract((a.w + b.w + c.w) * 3.7);
	float beyond = fract((p.w + q.w + r.w) * 3.7);
	ALBEDO = mix(colour(p3, q3, r3, beyond), colour(a3, b3, c3, tone), own);
	NORMAL = normalize((VIEW_MATRIX * vec4(mix(plane(p3, q3, r3), plane(a3, b3, c3), own), 0.0)).xyz);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	DIFFUSE_LIGHT += smoothstep(-0.2, 0.7, dot(NORMAL, LIGHT)) * ATTENUATION * LIGHT_COLOR / PI;
}
