// The ground as the show paints a background from a photograph: the scanned earth and moss, softened and
// drained toward one dry earth and one dull green, keeping a share of their own light and dark, with no ink.
// It is lit flat: no sheen and no relief, a slope turned from the sun one tone darker, and cast shadow cut hard
// into a cool tone, and it fades into the haze.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled, fog_disabled;

#include "res://dev/styles/anime/csm/haze.gdshaderinc"

uniform sampler2D mud_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mud_height : hint_default_black, filter_linear_mipmap, repeat_enable;
uniform sampler2D moss_height : hint_default_black, filter_linear_mipmap, repeat_enable;
uniform sampler2D moss_map : hint_default_black, filter_linear, repeat_disable;
uniform sampler2D noise : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform float map_size = 320.0;
uniform vec2 moss_edge = vec2(0.42, 0.72);
uniform float mud_tile = 2.6;
uniform float moss_tile = 2.2;
uniform vec3 earth : source_color = vec3(0.58, 0.53, 0.41);
uniform vec3 green : source_color = vec3(0.49, 0.55, 0.35);
uniform vec3 dry : source_color = vec3(0.66, 0.62, 0.47);
// The share of a scan's own light and dark kept, and how much blurrier than the screen it is read.
uniform float keeps = 0.55;
uniform float soften = 1.2;
uniform float slope_tone = 0.8;
// How much more of the ground the green takes from the earth than the moss map gives it.
uniform float greener = 0.35;

varying vec3 wp;

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float lum(vec3 c) {
	return dot(c, vec3(0.3, 0.59, 0.11));
}

vec3 scan(sampler2D tex, vec2 uv, float k) {
	vec2 a = uv;
	vec2 b = uv * 0.37 + vec2(0.43, 0.17);
	return mix(texture(tex, a, soften).rgb, texture(tex, b, soften).rgb, k);
}

void fragment() {
	vec2 xz = wp.xz;
	float k = smoothstep(0.3, 0.7, texture(noise, xz / 19.0).r);
	float ragged = texture(noise, xz / 6.1).r + texture(noise, xz / 1.7 + 0.3).r * 0.6 - 0.8;
	float moss = smoothstep(moss_edge.x, moss_edge.y, texture(moss_map, xz / map_size + 0.5).r + ragged * 0.16);
	vec2 mu = xz / mud_tile;
	vec2 su = xz / moss_tile + vec2(0.61, 0.29);
	float mh = mix(texture(mud_height, mu).r, texture(mud_height, mu * 0.37 + vec2(0.43, 0.17)).r, k);
	float sh = mix(texture(moss_height, su).r, texture(moss_height, su * 0.37 + vec2(0.43, 0.17)).r, k);
	float t = smoothstep(-0.25, 0.25, (moss + sh * 0.5) - (1.0 - moss + mh * 0.5) + greener);
	float own = mix(lum(scan(mud_albedo, mu, k)) / 0.16, lum(scan(moss_albedo, su, k)) / 0.16, t);
	float macro = texture(noise, xz / 83.0 + 0.5).r;
	vec3 tone = mix(mix(earth, dry, smoothstep(0.45, 0.75, macro)), green, t);
	tone *= clamp(mix(1.0, own, keeps), 0.55, 1.35) * mix(0.9, 1.06, macro);
	float veil = hazed(length(VERTEX));
	ALBEDO = tone * (1.0 - veil);
	EMISSION = haze * veil;
	ROUGHNESS = 1.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		float cast = smoothstep(0.38, 0.62, ATTENUATION);
		float faces = mix(slope_tone, 1.0, smoothstep(0.18, 0.26, dot(NORMAL, LIGHT)));
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * cast * faces;
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * ATTENUATION * max(dot(NORMAL, LIGHT), 0.0);
	}
}
