// The grass the background art paints over the hill: tufts of a few flat blades, dark at the root and catching the
// moon in one hard band at their tips, which thin out with distance as the realistic grass does (its custom data:
// r decides when a tuft goes, g and b how far its green strays). They sway as the show animates them, on twos.
// UV.x is a per-blade random, UV.y the height along the blade.
shader_type spatial;
render_mode cull_disabled, world_vertex_coords, specular_disabled;

uniform vec3 root : source_color = vec3(0.020, 0.060, 0.075);
uniform vec3 blade : source_color = vec3(0.060, 0.170, 0.170);
uniform vec3 tip : source_color = vec3(0.180, 0.380, 0.330);
uniform vec3 stray : source_color = vec3(0.110, 0.140, 0.230);
uniform vec3 mist : source_color = vec3(0.080, 0.180, 0.240);
uniform float mists = 0.012;
uniform float full_range = 9.0;
uniform float range = 46.0;
uniform vec2 wind = vec2(0.8, 0.45);
uniform float sway = 0.06;

varying float along;
varying vec3 tint;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	float left = 1.0 - smoothstep(full_range, range, distance(o, CAMERA_POSITION_WORLD));
	float s = smoothstep(INSTANCE_CUSTOM.r, INSTANCE_CUSTOM.r + 0.12, left * 1.12);
	along = UV.y;
	float t = floor(TIME * 12.0) / 12.0;
	float phase = t * 1.6 + dot(o.xz, wind) * 0.35 + UV.x * 5.0;
	vec2 bend = wind * (0.6 + 0.4 * sin(phase));
	VERTEX = o + (VERTEX - o) * s + vec3(bend.x, -0.1, bend.y) * sway * along * along * s;
	tint = mix(blade, stray, INSTANCE_CUSTOM.g * 0.6 + INSTANCE_CUSTOM.b * 0.3);
	NORMAL = vec3(0.0, 1.0, 0.0);
}

void fragment() {
	float far = length(VERTEX);
	vec3 c = mix(root, tint, smoothstep(0.0, 0.35, along));
	c = mix(c, tip, step(0.72 + 0.12 * fract(UV.x * 7.31), along));
	float air = 1.0 - exp(-mists * far);
	ALBEDO = c * (1.0 - air * 0.95);
	EMISSION = mist * air;
	ROUGHNESS = 1.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * smoothstep(0.45, 0.55, ATTENUATION) * smoothstep(0.55, 0.75, along);
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * smoothstep(0.02, 0.04, ATTENUATION) * 0.5;
	}
}
