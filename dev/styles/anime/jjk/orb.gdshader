// A lobbed bomb as a ball of cursed energy: a white-violet heart, a violet body and a ring of black ink round its
// edge, in hard steps by how squarely each point faces the eye. It glows past 1, so it blooms.
shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled;

uniform vec3 hot : source_color = vec3(0.96, 0.92, 1.0);
uniform vec3 flame : source_color = vec3(0.56, 0.34, 1.0);
uniform vec3 ink : source_color = vec3(0.012, 0.008, 0.03);
uniform float glare = 2.6;

void fragment() {
	float facing = dot(normalize(NORMAL), normalize(VIEW));
	ALBEDO = facing > 0.72 ? hot * glare * 1.4 : facing > 0.36 ? flame * glare : ink;
}
