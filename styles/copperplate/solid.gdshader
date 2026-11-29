shader_type spatial;
render_mode specular_disabled, ambient_light_disabled, fog_disabled;
// A realistic model drawn into the copperplate style until it has one of its own. Models whose builds store
// their grain space (UV and UV2: rest-pose metres, z along the fibres) are ruled across the fibres, which rings
// each timber and limb; a mesh without one, known by its UV not running a metre to the metre, or any mesh with
// `own` unset, is ruled across its own height instead. `pale` is its colour's tone and `shine` the highlight a
// metal keeps bare.
#include "ink.gdshaderinc"

uniform float pixels = 4.5;
uniform float pitch = 0.006;
uniform float pale = 0.8;
uniform float shine = 0.0;
uniform bool own = true;

varying vec3 grain;
varying vec3 place;

void vertex() {
	grain = vec3(UV, UV2.x);
	place = VERTEX.xzy;
}

void fragment() {
	float scale = length(fwidth(grain)) / max(length(fwidth(place)), 0.0000001);
	vec2 lines = own && scale > 0.4 && scale < 2.5
		? vec2(ruled(grain.z / pitch, pixels), ruled((grain.x + grain.y) * 0.7071 / pitch, pixels * 1.3))
		: vec2(ruled(place.z / pitch, pixels), ruled((place.x + place.y) * 0.7071 / pitch, pixels * 1.3));
	ALBEDO = vec3(pale, 0.0, 0.0);
	EMISSION = vec3(pale * sky_light(NORMAL, INV_VIEW_MATRIX), lines);
	ROUGHNESS = 1.0;
}

void light() {
	float gleam = pow(clamp(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0, 1.0), 24.0) * shine * ATTENUATION;
	DIFFUSE_LIGHT += vec3(shed(NORMAL, LIGHT, ATTENUATION, LIGHT_COLOR) + gleam / max(pale, 0.1), 0.0, 0.0);
}
