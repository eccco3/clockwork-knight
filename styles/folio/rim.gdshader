// Folio's ink round a figure fading from sight (styles/folio/fading.gdshader), which the lens, reading only what
// the view leaves whole, can't see: the figure's back faces pushed out across the view by the lens's contour weight
// and drawn in ink behind its faces, as see-through as it is, so a line stands wherever its edge meets what lies
// beyond, as the lens would draw it.
shader_type spatial;
render_mode unshaded, cull_front, depth_draw_never, shadows_disabled, fog_disabled;

#include "res://styles/folio/ink.gdshaderinc"

// The line's width in pixels at 1080 lines.
uniform float width = 1.9;
// The paint's own, in its order, so that `fade` is the instance's same one.
instance uniform vec3 tint : source_color = vec3(1.0);
instance uniform float fade = 0.0;

void vertex() {
	vec4 clip = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
	vec2 push = (PROJECTION_MATRIX * vec4(MODELVIEW_NORMAL_MATRIX * NORMAL, 0.0)).xy;
	if (dot(push, push) > 1e-12) {
		clip.xy += normalize(push) * width * VIEWPORT_SIZE.y / 1080.0 * 2.0 / VIEWPORT_SIZE * clip.w;
	}
	POSITION = clip;
}

void fragment() {
	ALBEDO = ink;
	ALPHA = (1.0 - fade) * (1.0 - hazed(length(VERTEX)));
}
