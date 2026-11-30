// Pulp's figures and things: flat paint in the colour of a mesh's points, whose alpha below 1 glows by itself, or
// in one `colour`, printed in three tones with a rim down the dark side (ink.gdshaderinc). A point's UV2.y says
// which paint one figure may vary from the next: 0.75 its skin, multiplied by `skin`, 0.5 its shirt, by `cloth`.
// The tones' borders wander a little by the noise laid in the grain space a mesh brings in its UV and UV2 (metres
// across it twice and along it), so they hold to the surface. A face's paint, as the realistic knight wears it, is
// laid over as shaders/knight_wood.gdshader does.
shader_type spatial;
render_mode ambient_light_disabled;

#include "res://styles/pulp/ink.gdshaderinc"

uniform bool points = true;
uniform vec3 colour : source_color = vec3(1.0);
uniform float glow = 0.0;
instance uniform vec3 skin : source_color = vec3(1.0);
instance uniform vec3 cloth : source_color = vec3(1.0);
// How far the tones' borders wander, in facing, and how coarsely, to the metre; and how coarsely the ink lines'
// weight (styles/pulp/lines.gdshader), which goes out as the roughness, swells and thins.
uniform float wander = 0.07;
uniform float wanders = 2.6;
uniform float weighs = 1.4;
uniform sampler2D paint_tex : source_color, hint_default_white, repeat_disable;
uniform vec3 paint_origin = vec3(0.0);
uniform vec3 paint_size = vec3(0.0);


void fragment() {
	vec3 grain = vec3(UV, UV2.x);
	vec3 base = points ? COLOR.rgb : colour;
	float lights = points ? 1.0 - COLOR.a : 0.0;
	if (points) {
		base *= abs(UV2.y - 0.75) < 0.1 ? skin : abs(UV2.y - 0.5) < 0.1 ? cloth : vec3(1.0);
	}
	if (paint_size.x > 0.0) {
		vec3 face = grain - paint_origin;
		vec2 at = vec2(0.5 + face.x / (2.0 * paint_size.x), (paint_size.z - face.z) / (paint_size.z - paint_size.y));
		base *= mix(vec3(1.0), texture(paint_tex, at).rgb, smoothstep(-0.012, -0.024, face.y));
	}
	ALBEDO = base * (1.0 - lights);
	EMISSION = base * (lights + glow);
	ROUGHNESS = weighed((texture(print, vec2(grain.z - grain.x, grain.y) * weighs).r - 0.5) * 2.4 + 0.5);
	SPECULAR = 0.0;
	blur = length(fwidth(NORMAL)) * 0.6;
	nudge = (texture(print, vec2(grain.x + grain.y * 0.7, grain.z) * wanders).r - 0.5) * wander;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec2 tone = lit(dot(NORMAL, LIGHT), ATTENUATION, to_half, to_full);
		DIFFUSE_LIGHT += toned(tone);
		float b = max(blur * 2.0, 0.012);
		float edge = smoothstep(rim_at - b, rim_at + b, 1.0 - dot(NORMAL, VIEW) + nudge * 0.6);
		SPECULAR_LIGHT += ink * (1.0 - tone.x) + rim * edge * (1.0 - tone.y);
	} else {
		SPECULAR_LIGHT += flashed(LIGHT_COLOR, ATTENUATION * max(dot(NORMAL, LIGHT), 0.0));
	}
}
