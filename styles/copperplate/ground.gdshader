shader_type spatial;
render_mode specular_disabled, ambient_light_disabled, fog_disabled, world_vertex_coords;
// The ground cut in sections: lines run across the land along `across`, lifted by its height so that they bend
// over every rise, and wander a little as a hand would lead them. Lit ground stays almost bare: there the lines
// break into short strokes, they thin away where the ground turns edge-on to the eye (the outline marks that
// horizon instead, so hummocks close by do not dazzle), and moss shows as a darker local tone.
#include "ink.gdshaderinc"

uniform float pixels = 7.0;
uniform float pitch = 0.035;
uniform float lift = 1.5;
uniform vec2 across = vec2(0.57, 0.82);
uniform sampler2D moss_map : filter_linear, repeat_disable;
uniform float map_size = 320.0;
uniform vec2 moss_edge = vec2(0.42, 0.72);
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;

varying vec3 world;

void vertex() {
	world = VERTEX;
}

void fragment() {
	float wander = texture(grain, world.xz * 0.011).r - 0.5;
	float along = dot(world.xz, vec2(across.y, -across.x));
	float over = dot(world.xz, across) + world.y * lift + wander * 1.4;
	float breaks = texture(grain, vec2(along * 0.021, over * 0.19)).r;
	float edge_on = 1.0 - smoothstep(0.04, 0.26, abs(dot(NORMAL, VIEW)));
	float moss = smoothstep(moss_edge.x, moss_edge.y, texture(moss_map, world.xz / map_size + 0.5).r);
	float pale = mix(0.52, 0.38, moss) - 0.10 * (texture(grain, world.xz * 0.05).r - 0.5);
	float close = 1.0 - smoothstep(2.5, 9.0, length(VERTEX));
	ALBEDO = vec3(pale, 0.0, 0.0);
	EMISSION = vec3(pale * sky_light(NORMAL, INV_VIEW_MATRIX), ruled(over / pitch, pixels) + smoothstep(0.42, 0.68, breaks) * 0.45 + edge_on * 0.7 + close * 0.3,
		ruled((along + world.y * 0.6) / pitch, pixels * 1.25) + edge_on);
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += vec3(shed(NORMAL, LIGHT, ATTENUATION, LIGHT_COLOR), 0.0, 0.0);
}
