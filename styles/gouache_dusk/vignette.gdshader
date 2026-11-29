// Gouache dusk's only pass over the screen: `colour` washed in toward the corners, by its alpha at most. It reads
// nothing of the picture, so it costs a blend.
shader_type canvas_item;

uniform vec4 colour : source_color = vec4(0.14, 0.07, 0.28, 0.3);

void fragment() {
	vec2 off = (UV - 0.5) * vec2(1.0, 0.8);
	COLOR = vec4(colour.rgb, colour.a * smoothstep(0.35, 0.95, length(off) * 1.5));
}
