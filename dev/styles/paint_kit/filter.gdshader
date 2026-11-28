shader_type canvas_item;
// The sketches' first screen pass: a Kuwahara filter, which gathers detail into flat dabs of paint, or a
// tilt-shift blur, which makes the scene a tabletop model.

uniform int mode = 0;
uniform float radius = 4.0;
uniform float focus = 0.55;
uniform float span = 0.18;

void fragment() {
	vec2 px = TEXTURE_PIXEL_SIZE;
	vec3 col = texture(TEXTURE, UV).rgb;
	if (mode == 1) {
		int r = int(radius);
		float best = 1e9;
		for (int q = 0; q < 4; q++) {
			vec2 way = vec2(q % 2 == 0 ? -1.0 : 1.0, q < 2 ? -1.0 : 1.0);
			vec3 sum = vec3(0.0);
			vec3 squares = vec3(0.0);
			float count = 0.0;
			for (int i = 0; i <= r; i++) {
				for (int j = 0; j <= r; j++) {
					vec3 c = texture(TEXTURE, UV + vec2(float(i), float(j)) * way * px).rgb;
					sum += c;
					squares += c * c;
					count += 1.0;
				}
			}
			vec3 mean = sum / count;
			vec3 spread = squares / count - mean * mean;
			float rough = spread.r + spread.g + spread.b;
			if (rough < best) {
				best = rough;
				col = mean;
			}
		}
	} else if (mode == 2) {
		float blur = smoothstep(0.0, 1.0, (abs(UV.y - focus) - span * 0.5) / span) * radius;
		if (blur > 0.3) {
			vec3 sum = vec3(0.0);
			for (int i = 0; i < 24; i++) {
				float a = float(i) * 2.39996;
				float d = sqrt((float(i) + 0.5) / 24.0) * blur;
				sum += texture(TEXTURE, UV + vec2(cos(a), sin(a)) * d * px).rgb;
			}
			col = sum / 24.0;
		}
	}
	COLOR = vec4(col, 1.0);
}
