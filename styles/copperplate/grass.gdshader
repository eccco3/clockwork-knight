shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled;
// A tuft of grass as pen strokes. The style's tuft mesh holds each blade's middle line: UV is the side of the
// blade (-1 or 1) and how far up it, the normal the way across it, UV2.x its half width. A blade is solid ink
// while it is thin on screen and never thinner than a stroke; close by it opens into two edges round bare
// paper. With distance fewer tufts are drawn, by their instance's first random number, and all are gone by `range`.

uniform float range = 46.0;
uniform float keeps = 0.22;
uniform float stroke = 1.1;
uniform vec2 wind = vec2(0.8, 0.45);
uniform float sway = 0.05;

varying float wide;

void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz;
	float far = distance(root, CAMERA_POSITION_WORLD);
	float kept = step(INSTANCE_CUSTOM.x, mix(1.0, keeps, smoothstep(6.0, range * 0.7, far))) * (1.0 - smoothstep(range * 0.85, range, far));
	float pixel = 2.0 * far / (PROJECTION_MATRIX[1][1] * VIEWPORT_SIZE.y);
	float taper = 1.0 - 0.9 * UV.y;
	float half = max(UV2.x * taper, stroke * pixel * 0.5 * (0.35 + 0.65 * taper) / max(length(MODEL_MATRIX[0].xyz), 0.01));
	wide = half * taper * length(MODEL_MATRIX[0].xyz) / pixel;
	float gust = sin(TIME * 1.3 + dot(root.xz, wind) * 0.7 + INSTANCE_CUSTOM.y * 6.0) * sway * UV.y * UV.y;
	VERTEX = (VERTEX + NORMAL * UV.x * half + vec3(wind.x, 0.0, wind.y) * gust) * kept;
	NORMAL = vec3(0.0, 1.0, 0.0);
}

void fragment() {
	float inside = smoothstep(2.2, 3.4, wide) * step(abs(UV.x), 1.0 - 1.3 / max(wide, 0.01));
	ALBEDO = mix(vec3(0.0), vec3(1.2, 4.0, 4.0), inside);
}
