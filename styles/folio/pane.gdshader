// Folio's leaded windows: the fog outside is the page's pale paper, a little bluer low down, each diamond pane
// its own flat wash, and the leading drawn in ink a steady pen's width whatever the distance. The lens leaves
// the panes alone and inks only their frames.
shader_type spatial;
render_mode ambient_light_disabled, cull_disabled, shadows_disabled, fog_disabled;

instance uniform vec2 size = vec2(1.6, 2.5);
uniform vec2 pane = vec2(0.105, 0.15);
uniform vec3 high : source_color = vec3(0.93, 0.92, 0.86);
uniform vec3 low : source_color = vec3(0.76, 0.81, 0.86);
uniform vec3 ink : source_color = vec3(0.10, 0.11, 0.19);
// The leading's width in pixels at 1080 lines.
uniform float lead = 1.3;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void fragment() {
	vec2 p = (UV - 0.5) * size;
	vec2 q = vec2(p.x / pane.x + p.y / pane.y, p.x / pane.x - p.y / pane.y);
	vec2 cell = floor(q);
	vec2 f = fract(q);
	vec2 off = min(f, 1.0 - f) / max(fwidth(q), vec2(1e-5));
	float px = min(off.x, off.y) * 1080.0 / VIEWPORT_SIZE.y;
	float leading = 1.0 - smoothstep(lead * 0.5 - 0.5, lead * 0.5 + 0.5, px);
	float up = 1.0 - UV.y + (hash(cell) - 0.5) * 0.25;
	vec3 wash = mix(low, high, step(0.45, up) * 0.6 + step(0.8, up) * 0.4) * mix(0.95, 1.03, hash(cell + 17.3));
	ALBEDO = vec3(0.0);
	EMISSION = mix(wash, ink, leading);
	ROUGHNESS = 0.99;
}

void light() {
}
