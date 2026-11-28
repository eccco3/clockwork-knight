// The lobbers' elixir behind glass: a green liquor that glows, its bright veins drifting through rest-pose grain
// space. A mesh's point colours say what else it shows: red is how much of a point is glass, and where none is,
// green is how much is the wax seal over the brass mount. A mesh without colours is all glass.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

uniform vec3 deep : source_color = vec3(0.01, 0.16, 0.03);
uniform vec3 bright : source_color = vec3(0.42, 1.0, 0.30);
uniform vec3 mount : source_color = vec3(0.90, 0.70, 0.34);
uniform vec3 seal : source_color = vec3(0.46, 0.065, 0.05);
uniform float glow = 2.6;
uniform float veins = 16.0;
uniform float drift = 0.35;

#include "knight_grain.gdshaderinc"

void fragment() {
	float glass = COLOR.r;
	vec3 p = gpos * veins + gseed * 7.0;
	float t = TIME * drift;
	float n = vnoise(p + vec3(0.0, t * 0.7, t)) * 0.6 + vnoise(p * 2.3 - vec3(t, 0.0, t * 0.5)) * 0.4;
	float vein = smoothstep(0.32, 0.72, n);
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	ALBEDO = mix(mix(mount, seal, COLOR.g), deep, glass);
	METALLIC = (1.0 - glass) * (1.0 - COLOR.g);
	ROUGHNESS = mix(0.32, 0.07, glass);
	SPECULAR = 0.7;
	// the liquor is thickest, and so brightest, seen through the flask's middle
	EMISSION = mix(deep, bright, vein) * glow * (0.35 + 0.65 * vein) * (0.45 + 0.55 * facing) * glass;
}
