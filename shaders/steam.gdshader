// The black steam a needle trails, laid out as shaders/steam.gdshaderinc says: a dark wisp that comes off the
// needle's end dense and fine, and swells, frays and fades out as it lingers.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, skip_vertex_transform, shadows_disabled;

#include "res://shaders/steam.gdshaderinc"

uniform vec3 colour : source_color = vec3(0.015, 0.015, 0.02);
uniform float dense = 0.9;

void fragment() {
	float frays = steam_noise(world * 40.0 + own * 7.0) * 0.6 + steam_noise(world * 110.0) * 0.4;
	float body = 1.0 - smoothstep(0.35, 1.0, abs(out_) / steam_swell() + (frays - 0.5) * 0.6 * life);
	ALBEDO = colour;
	ALPHA = life < 0.0 || life >= 1.0 ? 0.0 : body * dense * pow(1.0 - life, 1.6);
}
