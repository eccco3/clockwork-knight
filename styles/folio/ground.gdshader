// Folio's ground: a sage meadow in flat patches with hard, wandering edges, deeper green where the scene's moss
// map has moss and pale and worn where it has none, hatched in the shade along the world's own ground plan,
// so nothing slides as the view moves. Its shade begins while it still faces the sun a little, so that the
// hill's far flank lies in it, and far off it fades into the paper.
shader_type spatial;
render_mode world_vertex_coords, ambient_light_disabled;

#include "res://styles/folio/ink.gdshaderinc"

uniform sampler2D moss_map : repeat_disable, filter_linear;
uniform float map_size = 320.0;
uniform vec2 moss_edge = vec2(0.42, 0.72);
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform vec3 meadow : source_color = vec3(0.67, 0.70, 0.53);
uniform vec3 lush : source_color = vec3(0.58, 0.64, 0.48);
uniform vec3 worn : source_color = vec3(0.77, 0.76, 0.61);
// Where the land fades wholly into the paper.
uniform vec2 edge_of_page = vec2(122.0, 150.0);
// Ragged rounds laid on it in flat patches, each its middle's x and z, its mean radius, and how far its edge
// wanders, a share of the radius, and each ringed by a trodden fringe: darkened earth, as a lumber node's
// (scripts/lumber_node.gd), and cleared sand, as a tower site's (scripts/tower_site.gd).
const int ROUNDS = 12;
uniform vec4 earth_rounds[ROUNDS];
uniform int earth_count = 0;
uniform vec4 sand_rounds[ROUNDS];
uniform int sand_count = 0;
uniform vec3 earth : source_color = vec3(0.45, 0.38, 0.31);
uniform vec3 earth_deep : source_color = vec3(0.38, 0.32, 0.27);
uniform vec3 sand : source_color = vec3(0.87, 0.79, 0.61);
uniform vec3 sand_deep : source_color = vec3(0.81, 0.72, 0.54);
uniform float fringe = 1.18;

varying vec3 world;

void vertex() {
	world = VERTEX;
}

// A round's edge wanders out at most WANDERS of its share; one farther from `at` than REACH of its widest is
// passed by without sampling the grain, which costs, and its edges' steps are no wider than SHARPEST, so that
// where it is passed by and where sampled meet the steps see no jump.
const float WANDERS = 1.3;
const float REACH = 1.6;
const float SHARPEST = 0.3;

// 0 below `edge`, 1 above it, the step one pixel wide.
float cut(float edge, float x) {
	float w = max(fwidth(x), 1e-4);
	return smoothstep(edge - w, edge + w, x);
}

// `far`, or if nearer, how far `at` lies within round `c`, as a share of its ragged radius there: below 1 within
// it and below `fringe` within its fringe; `fine` is the fine grain's.
float nearer(float far, vec4 c, vec2 at, float fine) {
	vec2 d = at - c.xy;
	float reach = c.z * (1.0 + c.w * WANDERS) * REACH;
	if (dot(d, d) > reach * reach) {
		return far;
	}
	float wander = (textureLod(grain, vec2(atan(d.y, d.x) * 0.159, c.x * 0.01), 0.0).r - 0.5) * 2.0 + (fine - 0.5) * 0.6;
	return min(far, length(d) / (c.z * (1.0 + c.w * wander)));
}

// `base` with rounds of `ground` laid on it, `far` from the nearest as nearer() finds it: its fringe worn.
vec3 laid(vec3 base, float far, vec3 ground) {
	float w = clamp(fwidth(far), 1e-4, SHARPEST);
	base = mix(base, worn, 1.0 - smoothstep(fringe - w, fringe + w, far));
	return mix(base, ground, 1.0 - smoothstep(1.0 - w, 1.0 + w, far));
}

void fragment() {
	vec3 broad = texture(grain, world.xz * 0.019).rgb;
	vec3 fine = texture(grain, world.xz * 0.13).rgb;
	float moss = texture(moss_map, world.xz / map_size + 0.5).r + (broad.r - 0.5) * 0.3 + (fine.g - 0.5) * 0.07;
	vec3 base = mix(meadow, lush, cut(moss_edge.y - 0.02, moss));
	base = mix(base, worn, 1.0 - cut(moss_edge.x - 0.06, moss));
	// within rounds, the deep colour in patches
	float patch = cut(0.55, fine.b + (broad.g - 0.5) * 0.4);
	float from = 1e3;
	for (int k = 0; k < min(earth_count, ROUNDS); k++) {
		from = nearer(from, earth_rounds[k], world.xz, fine.g);
	}
	base = laid(base, from, mix(earth, earth_deep, patch));
	from = 1e3;
	for (int k = 0; k < min(sand_count, ROUNDS); k++) {
		from = nearer(from, sand_rounds[k], world.xz, fine.g);
	}
	base = laid(base, from, mix(sand, sand_deep, patch));
	base *= 1.0 + (broad.b - 0.5) * 0.06;
	strokes = pen(world.xz, 0.0, VIEWPORT_SIZE);
	float far = length(VERTEX);
	veil = max(hazed(far), smoothstep(edge_of_page.x, edge_of_page.y, far));
	blur = blurred(NORMAL, VIEW_MATRIX);
	ALBEDO = base * (1.0 - veil);
	EMISSION = paper * veil;
	ROUGHNESS = 0.03;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		sunlit(dot(NORMAL, LIGHT), ATTENUATION, 0.0, strokes, veil, DIFFUSE_LIGHT, SPECULAR_LIGHT);
	} else {
		lamplit(LIGHT_COLOR, ATTENUATION * (dot(NORMAL, LIGHT) * 0.4 + 0.6) / PI, DIFFUSE_LIGHT);
	}
}
