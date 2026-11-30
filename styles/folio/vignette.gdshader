// Folio's wash over the finished picture: `colour` laid in toward the corners, by its alpha at most, as a tint
// pools at a plate's edges. It reads nothing of the picture, so it costs a blend.
shader_type canvas_item;

uniform vec4 colour : source_color = vec4(0.17, 0.23, 0.42, 0.16);

void fragment() {
	vec2 off = (UV - 0.5) * vec2(1.0, 0.75);
	COLOR = vec4(colour.rgb, colour.a * smoothstep(0.42, 1.0, length(off) * 1.55));
}
