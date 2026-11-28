shader_type spatial;
render_mode cull_disabled, ambient_light_disabled;
// Every sketched surface: vertex colour under a painted light of three tones, with optional brush dabs, ground
// patches and haze. The one directional light is the key; its shadow falls into the shade tone.

#include "res://dev/styles/paint_kit/paint.gdshaderinc"

uniform vec3 shade_col : source_color = vec3(0.5, 0.5, 0.75);
uniform vec3 mid_col : source_color = vec3(0.9, 0.9, 0.9);
uniform vec3 lit_col : source_color = vec3(1.0, 1.0, 1.0);
uniform float lit_gain = 1.0;
uniform float t_shade = 0.42;
uniform float t_lit = 0.72;
uniform float soft = 0.08;
uniform float brush = 0.0;
uniform float brush_scale = 3.0;
uniform float cast = 1.0;
uniform vec3 sky_col : source_color = vec3(0.0, 0.0, 0.0);
uniform vec3 bounce_col : source_color = vec3(0.0, 0.0, 0.0);
uniform float streak = 0.0;
uniform vec3 rim_col : source_color = vec3(0.0, 0.0, 0.0);
uniform float rim_gain = 1.0;
uniform float rim_power = 3.0;
uniform vec3 spec_col : source_color = vec3(0.45, 0.45, 0.45);
uniform float glow = 1.0;
uniform float omni = 1.0;
uniform float mottle = 0.0;

uniform float dab_freq = 0.0;
uniform float dab_len = 0.3;
uniform float dab_val = 0.2;
uniform float dab_hue = 0.1;
uniform float dab_gap = 0.0;
uniform float dab_body = 0.3;
uniform float dab_wobble = 0.6;
uniform float fleck = 0.0;
uniform vec3 fleck_a : source_color = vec3(1.0, 0.5, 0.1);
uniform vec3 fleck_b : source_color = vec3(0.1, 0.5, 0.6);
uniform vec3 under_col : source_color = vec3(0.08, 0.1, 0.2);
uniform bool ground = false;

uniform float patch_amt = 0.0;
uniform float patch_scale = 0.08;
uniform float patch_edge = 0.12;
uniform vec3 patch_a : source_color = vec3(0.3, 0.5, 0.2);
uniform vec3 patch_b : source_color = vec3(0.5, 0.4, 0.2);

uniform vec3 haze_col : source_color = vec3(0.7, 0.8, 0.9);
uniform vec3 haze_far : source_color = vec3(0.7, 0.8, 0.9);
uniform float haze = 0.004;

varying vec3 w_pos;
varying vec3 w_nrm;
varying float f_brush;
varying float f_shiny;

void vertex() {
	w_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	w_nrm = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

void fragment() {
	vec3 col = pow(COLOR.rgb, vec3(2.2));
	float glowing = clamp(1.0 - COLOR.a * 2.0, 0.0, 1.0);
	f_shiny = clamp(1.0 - abs(COLOR.a - 0.5) * 2.0, 0.0, 1.0);
	if (patch_amt > 0.0) {
		float edge = (noise2(w_pos.xz * 2.3) - 0.5) * patch_edge + (noise2(w_pos.xz * 9.0) - 0.5) * patch_edge * 0.4;
		float a = fbm2(w_pos.xz * patch_scale) + edge;
		float b = fbm2(w_pos.xz * patch_scale * 2.7 + vec2(31.0, 7.0)) + edge;
		col = mix(col, patch_a, smoothstep(0.52, 0.56, a) * patch_amt);
		col = mix(col, patch_b, smoothstep(0.6, 0.63, b) * patch_amt);
	}
	if (dab_freq > 0.0) {
		float s;
		float t;
		if (ground) {
			float r = length(w_pos.xz) + (fbm2(w_pos.xz * 0.11) - 0.5) * 9.0 * dab_wobble;
			s = r * dab_freq;
			t = atan(w_pos.x, w_pos.z) * max((floor(s) + 0.5) / dab_freq, 2.0) / dab_len;
		} else {
			s = UV.y * dab_freq + (noise2(UV * 4.0) - 0.5) * dab_wobble;
			t = UV.x / dab_len;
		}
		col = daub(col, dab(s, t), dab_val, dab_hue, fleck, fleck_a, fleck_b, dab_gap, under_col, dab_body);
	}
	// brushwork: soft blotches in space, and streaks running round each form
	float strokes = noise2(UV * vec2(3.0, 34.0) * brush_scale * 0.3) * 0.6 + noise2(UV * vec2(7.0, 90.0) * brush_scale * 0.3) * 0.4;
	float blotch = mix(fbm3(w_pos * brush_scale), strokes, streak) - 0.5;
	col *= 1.0 + blotch * mottle;
	f_brush = blotch * brush;
	col = max(col, vec3(0.0));
	ALBEDO = col * (1.0 - glowing);
	EMISSION = col * glowing * glow;
	ROUGHNESS = 1.0;
	float far = length(VERTEX);
	FOG = vec4(mix(haze_col, haze_far, smoothstep(30.0, 260.0, far)), 1.0 - exp(-pow(far * haze, 1.4)));
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		float k = ndl * 0.5 + 0.5;
		k = min(k, mix(mix(1.0, t_shade - soft - 0.06, cast), 1.0, ATTENUATION)) + f_brush;
		vec3 tone = mix(shade_col, mid_col, smoothstep(t_shade - soft, t_shade + soft, k));
		tone = mix(tone, lit_col * lit_gain, smoothstep(t_lit - soft, t_lit + soft, k));
		DIFFUSE_LIGHT += tone + sky_col * max(w_nrm.y, 0.0) + bounce_col * max(-w_nrm.y, 0.0);
		float rim = pow(clamp(1.0 - dot(NORMAL, VIEW), 0.0, 1.0), rim_power) * smoothstep(-0.2, 0.5, ndl);
		SPECULAR_LIGHT += rim_col * rim_gain * rim * (0.35 + 0.65 * ATTENUATION);
		float glint = smoothstep(0.9, 0.95, dot(NORMAL, normalize(LIGHT + VIEW)));
		SPECULAR_LIGHT += spec_col * glint * f_shiny * ATTENUATION;
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * (ndl * 0.5 + 0.5) * omni / PI;
	}
}
