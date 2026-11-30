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

varying vec3 world;

void vertex() {
	world = VERTEX;
}

// 0 below `edge`, 1 above it, the step one pixel wide.
float cut(float edge, float x) {
	float w = max(fwidth(x), 1e-4);
	return smoothstep(edge - w, edge + w, x);
}

void fragment() {
	vec3 broad = texture(grain, world.xz * 0.019).rgb;
	vec3 fine = texture(grain, world.xz * 0.13).rgb;
	float moss = texture(moss_map, world.xz / map_size + 0.5).r + (broad.r - 0.5) * 0.3 + (fine.g - 0.5) * 0.07;
	vec3 base = mix(meadow, lush, cut(moss_edge.y - 0.02, moss));
	base = mix(base, worn, 1.0 - cut(moss_edge.x - 0.06, moss));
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
