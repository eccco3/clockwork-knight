// Pulp's page, multiplied over the finished picture: newsprint's warm tone, a little of its tooth, and printer's
// purple drawn in toward the corners. It belongs to the page, not the world, so it holds still on the screen; it
// reads nothing of the picture, so it costs a blend.
shader_type canvas_item;
render_mode blend_mul;

uniform sampler2D print : repeat_enable, filter_linear_mipmap;
uniform vec3 page : source_color = vec3(1.0, 0.975, 0.93);
uniform float tooth = 0.05;
uniform vec4 corners : source_color = vec4(0.36, 0.16, 0.42, 0.45);

void fragment() {
	float grain = texture(print, FRAGCOORD.xy / 190.0).g;
	vec2 off = (SCREEN_UV - 0.5) * vec2(1.0, 0.75);
	float drawn_in = smoothstep(0.42, 0.9, length(off) * 1.45) * corners.a;
	COLOR = vec4(page * (1.0 - tooth * grain) * mix(vec3(1.0), corners.rgb, drawn_in), 1.0);
}
