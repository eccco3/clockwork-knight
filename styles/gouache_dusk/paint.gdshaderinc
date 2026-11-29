// Gouache dusk's paint, shared by everything it lights: opaque matt colour in three flat tones under the low sun,
// a rim of its orange round what stands against it, and a blast's lamp as two flat steps of its green. `brush` is
// laid by each shader in its own surface, never across the screen, so the brushwork stays put as things move:
// its red is flat dabs of paint, its green the tooth of the paper, its blue broad soft blotches.

uniform sampler2D brush : repeat_enable, filter_linear_mipmap;
// What paint in shade, in half light and in the sun is multiplied by.
uniform vec3 shade : source_color = vec3(0.36, 0.33, 0.66);
uniform vec3 mid : source_color = vec3(0.80, 0.80, 0.92);
uniform vec3 lit : source_color = vec3(1.0, 0.76, 0.50);
uniform float lit_gain = 1.2;
// How far round from the sun the shade and the full light begin, 0 facing away to 1 facing it, and how soft
// the edge between tones is.
uniform float t_shade = 0.5;
uniform float t_lit = 0.62;
uniform float soft = 0.025;
uniform vec3 rim : source_color = vec3(1.0, 0.60, 0.28);
uniform float rim_gain = 1.3;
uniform float rim_at = 0.62;
// The dusk haze that distance lays over everything, and how fast it thickens.
uniform vec3 haze : source_color = vec3(0.86, 0.56, 0.58);
uniform float thickens = 0.0034;

varying float wobble;
varying float veil;

// How much of the haze lies over a thing `far` metres off: a shader keeps it in `veil`, dims its paint by it and
// glows with as much of `haze`, so that the haze is paint too and no fog of the scene is needed.
float hazed(float far) {
	return 1.0 - exp(-pow(far * thickens, 1.4));
}

// The tone of paint that faces the sun by `facing` (-1 to 1) and is `shadowed` (0 wholly), its edges nudged by
// the shader's `wobble`.
vec3 sunlit(float facing, float shadowed) {
	float k = min(facing * 0.5 + 0.5, mix(t_shade - 0.2, 1.0, smoothstep(0.3, 0.7, shadowed))) + wobble;
	vec3 tone = mix(shade, mid, smoothstep(t_shade - soft, t_shade + soft, k));
	return mix(tone, lit * lit_gain, smoothstep(t_lit - soft, t_lit + soft, k));
}

// The sun's rim on an edge seen `grazing` (0 face on to 1 edge on).
vec3 rimlit(float grazing, float facing, float shadowed) {
	return rim * rim_gain * smoothstep(rim_at - soft, rim_at + soft, grazing + wobble * 0.6)
		* smoothstep(-0.4, 0.1, facing) * mix(0.15, 1.0, shadowed) * (1.0 - veil);
}

// A lamp's light as two flat steps: a faint one as far as it reaches and a strong one close by, so that a
// blast tints the mob round it and repaints only what stands in it.
vec3 lamplit(vec3 colour, float reaches) {
	vec3 light = colour * reaches;
	float much = max(light.r, max(light.g, light.b));
	return much > 0.0001 ? light / much * (smoothstep(0.03, 0.045, much) * 0.14 + smoothstep(0.5, 0.6, much) * 0.36) : vec3(0.0);
}
