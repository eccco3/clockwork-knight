// Pulp's sparks off the knight: specks of one hot `colour` that burn `bloom` past the page's white for the glow to
// catch, unlit and never ringed by the lens, as the blasts' sparks are.
shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled;

uniform vec3 colour : source_color = vec3(1.0, 0.58, 0.2);
uniform float bloom = 0.0;

void fragment() {
	ALBEDO = colour * (1.0 + bloom);
	ROUGHNESS = 0.0;  // the lens never inks it: styles/pulp/lines.gdshader
}
