// Pulp's grass: tufts of a few sharp blades in solid ink, whatever the light. One tuft in `share` stays, and tufts
// thin out with distance as the realistic grass does: one stays while its INSTANCE_CUSTOM.r is below the share
// left at that distance, and shrinks away as it crosses. UV.x is a blade's random number, UV.y the height up it.
shader_type spatial;
render_mode cull_disabled, world_vertex_coords, unshaded, shadows_disabled, fog_disabled;

uniform vec3 ink : source_color = vec3(0.043, 0.039, 0.063);
uniform float share = 0.35;
uniform float full_range = 14.0;
uniform float range = 46.0;
uniform float sway = 0.05;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	float left = (1.0 - smoothstep(full_range, range, distance(o, CAMERA_POSITION_WORLD))) * share;
	float s = smoothstep(INSTANCE_CUSTOM.r, INSTANCE_CUSTOM.r + 0.05, left * 1.05);
	float lean = sin(TIME * 1.3 + o.x * 0.31 + o.z * 0.23 + UV.x * 6.0);
	VERTEX = o + (VERTEX - o) * s + vec3(0.8, 0.0, 0.45) * lean * sway * UV.y * UV.y * s;
}

void fragment() {
	ALBEDO = ink;
}
