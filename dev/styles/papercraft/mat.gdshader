shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
// A cutting mat: a ruled grid, a metre to the square and bolder every five.

uniform vec3 mat : source_color = vec3(0.07, 0.27, 0.22);
uniform vec3 rule : source_color = vec3(0.45, 0.68, 0.55);

varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float lines(vec2 p, float every, float wide) {
	vec2 g = abs(fract(p / every - 0.5) - 0.5) * every;
	vec2 w = fwidth(p) * 1.2;
	return max(1.0 - smoothstep(wide, wide + w.x, g.x), 1.0 - smoothstep(wide, wide + w.y, g.y));
}

void fragment() {
	float ruled = max(lines(at.xz, 1.0, 0.012) * 0.55, lines(at.xz, 5.0, 0.03));
	ALBEDO = mix(mat, rule, ruled * (1.0 - smoothstep(60.0, 160.0, length(at.xz - CAMERA_POSITION_WORLD.xz))));
	ROUGHNESS = 1.0;
}
