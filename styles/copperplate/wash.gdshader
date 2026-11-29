shader_type spatial;
render_mode unshaded, fog_disabled;
// The elixir: the style's one colour, a green wash ruled with lines of one weight that thin toward the light
// from above.
#include "ink.gdshaderinc"

uniform float pixels = 4.5;
uniform float pitch = 0.004;
uniform float strength = 1.0;

varying vec3 own;

void vertex() {
	own = VERTEX;
}

void fragment() {
	float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
	ALBEDO = vec3(4.0 + strength, ruled(own.y / pitch, pixels) + 0.5 + 0.5 * up, 4.0);
}
