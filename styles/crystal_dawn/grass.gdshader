// Crystal dawn's grass: a few flat shards to a tuft, lit as the ground under them. One tuft in `share` stays, and
// tufts thin out with distance as the realistic grass does: one stays while its INSTANCE_CUSTOM.r is below the
// share left at that distance. UV.x is a shard's random number, UV.y the height along it.
shader_type spatial;
render_mode cull_disabled, world_vertex_coords, specular_disabled;

uniform vec3 root : source_color = vec3(0.30, 0.62, 0.56);
uniform vec3 tip : source_color = vec3(0.90, 0.95, 0.62);
uniform vec3 cool : source_color = vec3(0.50, 0.74, 0.82);
uniform float share = 0.7;
uniform float full_range = 12.0;
uniform float range = 46.0;
uniform float sway = 0.05;

varying vec3 colour;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	float left = (1.0 - smoothstep(full_range, range, distance(o, CAMERA_POSITION_WORLD))) * share;
	float s = smoothstep(INSTANCE_CUSTOM.r, INSTANCE_CUSTOM.r + 0.05, left * 1.05);
	float lean = sin(TIME * 1.3 + o.x * 0.31 + o.z * 0.23 + UV.x * 6.0);
	VERTEX = o + (VERTEX - o) * s + vec3(0.8, 0.0, 0.45) * lean * sway * UV.y * UV.y * s;
	colour = mix(root, mix(tip, cool, step(0.62, INSTANCE_CUSTOM.g)), UV.y) * mix(0.9, 1.08, fract(UV.x * 7.31));
}

void fragment() {
	ALBEDO = colour;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	DIFFUSE_LIGHT += smoothstep(-0.2, 0.7, dot(NORMAL, LIGHT)) * ATTENUATION * LIGHT_COLOR / PI;
}
