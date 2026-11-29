// Gouache dusk's figures and things: flat paint in the colour of a mesh's points, whose alpha below 1 glows by
// itself, or in one `colour`; brushed along the grain space a mesh brings in its UV and UV2 (metres across it
// twice and along it), as the realistic figures' and the style's own grinner do. `tint` varies one figure from
// the next. A face's paint, as the realistic knight wears it, is laid over as shaders/knight_wood.gdshader does.
shader_type spatial;
render_mode ambient_light_disabled;

#include "res://styles/gouache_dusk/paint.gdshaderinc"

uniform bool points = true;
uniform vec3 colour : source_color = vec3(1.0);
instance uniform vec3 tint : source_color = vec3(1.0);
uniform float glow = 0.0;
// Dabs to the metre across the grain and along it, and how far a dab's tone strays.
uniform vec2 dabs = vec2(7.0, 1.6);
uniform float mottle = 0.16;
uniform sampler2D paint_tex : source_color, hint_default_white, repeat_disable;
uniform vec3 paint_origin = vec3(0.0);
uniform vec3 paint_size = vec3(0.0);


void fragment() {
	vec3 grain = vec3(UV, UV2.x);
	vec3 stroke = texture(brush, vec2(grain.x + grain.y * 0.7, grain.z) * dabs).rgb;
	vec3 base = points ? COLOR.rgb : colour;
	float lights = points ? 1.0 - COLOR.a : 0.0;
	if (paint_size.x > 0.0) {
		vec3 face = grain - paint_origin;
		vec2 at = vec2(0.5 + face.x / (2.0 * paint_size.x), (paint_size.z - face.z) / (paint_size.z - paint_size.y));
		base *= mix(vec3(1.0), texture(paint_tex, at).rgb, smoothstep(-0.012, -0.024, face.y));
	}
	base *= tint * (1.0 + (stroke.r - 0.5) * mottle);
	ALBEDO = base * (1.0 - lights);
	EMISSION = base * (lights + glow);
	ROUGHNESS = 1.0;
	veil = hazed(length(VERTEX));
	ALBEDO *= 1.0 - veil;
	EMISSION = EMISSION * (1.0 - veil) + haze * veil;
	wobble = (stroke.b - 0.5) * 0.14 + (stroke.g - 0.5) * 0.05;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 n = normalize(NORMAL);
		float facing = dot(n, LIGHT);
		DIFFUSE_LIGHT += sunlit(facing, ATTENUATION);
		SPECULAR_LIGHT += rimlit(1.0 - dot(n, VIEW), facing, ATTENUATION);
	} else {
		DIFFUSE_LIGHT += lamplit(LIGHT_COLOR, ATTENUATION * (dot(NORMAL, LIGHT) * 0.4 + 0.6) / PI);
	}
}
