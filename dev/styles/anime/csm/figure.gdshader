// A figure drawn as the show draws one: its paint chart's flat colour, lit in one hard tone and shaded in another,
// with a thin white rim where the light comes from behind it. The chart's alpha says how a texel shades: 0.5 as
// the light falls, toward 0 into the shade (0.15 and under in the deeper tone), toward 1 into the light. Cast
// shadow is cut hard as well. The shade is the figures' own, warmer than the background's. Its ink line is the next
// pass, hull.gdshader. With `points` the colours and their alphas come on the mesh's points instead, for the
// background's props.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled, fog_disabled, ambient_light_disabled;

#include "res://dev/styles/anime/csm/haze.gdshaderinc"

uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic;
uniform bool points = false;
uniform vec3 shade : source_color = vec3(0.6, 0.52, 0.56);
// The deeper tone, a share of the shade, where the chart asks for it or the form turns well away from the sun.
uniform float deep = 0.62;
uniform float deep_turn = -0.5;
uniform float rim = 0.75;
uniform float rim_cut = 0.74;
uniform float glow = 0.0;
instance uniform vec3 tint = vec3(1.0);

varying float bias;
varying float veil;

void fragment() {
	vec4 p = points ? COLOR : texture(paint, UV);
	bias = p.a;
	veil = hazed(length(VERTEX));
	vec3 colour = p.rgb * tint * (p.a < 0.15 ? deep : 1.0);
	ALBEDO = colour * (1.0 - veil);
	EMISSION = (colour * shade + p.rgb * glow) * (1.0 - veil) + haze * veil;
	ROUGHNESS = 1.0;
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	float push = (0.5 - bias) * 2.4;
	float cast = smoothstep(0.4, 0.6, ATTENUATION);
	float lit = bias > 0.97 ? 1.0 : step(0.0, facing - push) * cast;
	float core = LIGHT_IS_DIRECTIONAL ? step(facing, deep_turn) * (1.0 - lit) : 0.0;
	DIFFUSE_LIGHT += LIGHT_COLOR / PI * (lit - core * (1.0 - deep) * 0.6);
	float edge = step(rim_cut, 1.0 - dot(NORMAL, VIEW)) * step(0.05, facing) * smoothstep(0.0, 0.5, -dot(LIGHT, VIEW));
	SPECULAR_LIGHT += LIGHT_COLOR / PI * edge * cast * rim * (1.0 - veil) * (LIGHT_IS_DIRECTIONAL ? 1.0 : 0.3);
}
