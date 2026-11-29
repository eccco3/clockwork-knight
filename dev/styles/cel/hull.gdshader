shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, fog_disabled;
// An outline as an inverted hull: the figure's back faces pushed out along its normals, `width` pixels at
// 1080p whatever the distance within `near` metres and thinning to `thin` of that beyond. The line is `ink`,
// or with `own` the figure's own colour darkened that far towards it. `gain` brightens it into bloom.

uniform float width = 2.0;
uniform float near = 7.0;
uniform float thin = 0.4;
uniform vec3 ink : source_color = vec3(0.03);
uniform float own = 0.0;
uniform float own_dark = 0.3;
uniform float gain = 1.0;

varying vec3 col;

void vertex() {
	vec4 clip = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
	vec3 n = mat3(PROJECTION_MATRIX) * (MODELVIEW_NORMAL_MATRIX * NORMAL);
	vec2 dir = n.xy * VIEWPORT_SIZE;
	dir /= max(length(dir), 0.0001);
	float w = width * VIEWPORT_SIZE.y / 1080.0 * mix(thin, 1.0, clamp(near / clip.w, 0.0, 1.0));
	clip.xy += dir * w * 2.0 / VIEWPORT_SIZE * clip.w;
	POSITION = clip;
	col = mix(ink, pow(COLOR.rgb, vec3(2.2)) * own_dark, own) * gain;
}

void fragment() {
	ALBEDO = col;
}
