// Folio's fire: flames cut from flat paper, on cards that turn about the upright to the camera. A hearth card is
// a tongue torn by scrolling noise into three flat bands, red-orange, yellow and a cream heart, each band its
// own part so the lens inks round the card and between its bands, and they wriggle as the noise climbs. With
// `candle`, the card is a candle's small teardrop, cream inside orange, sweeping and stretching on its own beat,
// drawn round in ink here, since the lens would drown a shape so small. Nothing is blended.
shader_type spatial;
render_mode ambient_light_disabled, cull_disabled, shadows_disabled, fog_disabled;

uniform bool candle = false;
uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
uniform float speed = 1.0;
uniform float seed = 0.0;
uniform float lean = 0.0;
uniform float quad_size = 0.3;
uniform vec3 tip : source_color = vec3(0.86, 0.38, 0.22);
uniform vec3 middle : source_color = vec3(0.96, 0.70, 0.30);
uniform vec3 heart : source_color = vec3(0.99, 0.93, 0.72);
uniform vec3 ink : source_color = vec3(0.10, 0.11, 0.19);

varying float flick;
varying float sway;

void vertex() {
	vec3 wp = MODEL_MATRIX[3].xyz;
	float ph = fract(sin(dot(wp.xz + wp.y, vec2(12.9898, 78.233))) * 43758.5453);
	float t = TIME * 6.0 + ph * 40.0;
	sway = sin(t) * 0.6 + sin(t * 2.7 + 1.3) * 0.4;
	flick = 0.88 + 0.12 * sin(t * 2.1) * sin(t * 0.63 + ph * 6.0);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
		vec4(normalize(cross(vec3(0.0, 1.0, 0.0), INV_VIEW_MATRIX[2].xyz)), 0.0),
		vec4(0.0, 1.0, 0.0, 0.0),
		vec4(normalize(cross(INV_VIEW_MATRIX[0].xyz, vec3(0.0, 1.0, 0.0))), 0.0),
		MODEL_MATRIX[3]);
	MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);
}

void fragment() {
	vec3 col;
	float alpha;
	float code;
	if (candle) {
		vec2 q = vec2(UV.x - 0.5, 0.5 - UV.y) * quad_size;
		float lift = clamp((q.y + 0.045) / 0.095, 0.0, 1.0);
		q.x -= sway * lift * lift * 0.008;
		vec2 p = vec2(q.x / 0.024, q.y / (0.05 * (0.94 + 0.12 * flick)));
		float r = 0.62 * sqrt(clamp(1.0 - (p.y + 0.35) / 1.35, 0.0, 1.0)) * smoothstep(-1.0, -0.5, p.y);
		float d = r > 0.001 && abs(p.y) < 1.0 ? abs(p.x) / r : 2.0;
		// round the bottom of the drop
		d = max(d, smoothstep(-0.55, -1.0, p.y) * 1.5);
		alpha = step(d, 1.0);
		float aa = fwidth(d) * 1.2;
		float line = smoothstep(1.0 - aa * 1.6, 1.0 - aa * 0.4, d);
		col = mix(mix(heart, middle, step(0.5, d)), ink, line);
		code = 0.99;
	} else {
		float h = 1.0 - UV.y;
		float t = TIME * speed * 0.7 + seed * 7.31;
		float n1 = texture(noise_tex, vec2(UV.x * 0.38 + seed * 0.37, h * 0.32 - t * 0.34)).r;
		float n2 = texture(noise_tex, vec2(UV.x * 0.8 - seed * 0.61, h * 0.65 - t * 0.6)).r;
		float x = (UV.x - 0.5) * 2.0;
		x += (n1 - 0.5) * 0.5 * h + (n2 - 0.5) * 0.25 * h + lean * h;
		float v = 1.0 - x * x * (1.3 + 3.2 * h) - h * 0.95;
		v += (n1 - 0.5) * 1.0 * (0.2 + h);
		v *= smoothstep(0.0, 0.06, h) * (1.0 - smoothstep(0.85, 1.0, h));
		v *= 1.0 - smoothstep(0.75, 1.0, abs(UV.x - 0.5) * 2.0);
		alpha = step(0.08, v);
		float band = step(0.3, v) + step(0.6, v);
		col = band > 1.5 ? heart : band > 0.5 ? middle : tip;
		code = 0.62 + 0.05 * band + 0.012 * seed;
	}
	ALPHA = alpha;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ALBEDO = vec3(0.0);
	EMISSION = col;
	ROUGHNESS = code;
}

void light() {
}
