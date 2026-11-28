shader_type canvas_item;
// The sketches' last screen pass: the paint's relief under a raking light, canvas weave or paper grain, flat
// steps of tone, a grade and a vignette.

uniform float relief = 0.0;
uniform float relief_px = 1.5;
uniform vec2 relief_from = vec2(-0.7, -0.7);
uniform float weave = 0.0;
uniform float weave_px = 5.0;
uniform float grain = 0.0;
uniform float grain_px = 2.0;
uniform float steps = 0.0;
uniform float saturation = 1.0;
uniform float contrast = 1.0;
uniform vec3 tint : source_color = vec3(1.0, 1.0, 1.0);
uniform float vignette = 0.0;
uniform vec3 vignette_col : source_color = vec3(0.0, 0.0, 0.0);

float hash21(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float noise2(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
		mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x), f.y);
}

float lum(sampler2D tex, vec2 uv) {
	return dot(texture(tex, uv).rgb, vec3(0.3, 0.55, 0.15));
}

void fragment() {
	vec2 px = TEXTURE_PIXEL_SIZE;
	vec2 at = UV / px;
	vec3 col = texture(TEXTURE, UV).rgb;
	if (relief > 0.0) {
		vec2 e = px * relief_px;
		vec2 slope = vec2(lum(TEXTURE, UV + vec2(e.x, 0.0)) - lum(TEXTURE, UV - vec2(e.x, 0.0)), lum(TEXTURE, UV + vec2(0.0, e.y)) - lum(TEXTURE, UV - vec2(0.0, e.y)));
		float rake = dot(slope, normalize(relief_from)) * relief * 6.0;
		col *= 1.0 + clamp(rake, -0.45, 0.6);
		col += vec3(1.0, 0.97, 0.9) * pow(clamp(rake, 0.0, 1.0), 2.0) * 0.5;
	}
	if (weave > 0.0) {
		float warp = sin(at.x * PI / weave_px) * sin(at.y * PI / weave_px);
		float thread = warp * 0.5 + (noise2(at / weave_px * 0.7) - 0.5);
		col *= 1.0 + thread * weave;
	}
	if (grain > 0.0) {
		float g = noise2(at / grain_px) * 0.6 + noise2(at / grain_px * 0.31 + 5.0) * 0.4 - 0.5;
		col *= 1.0 + g * grain;
	}
	float grey = dot(col, vec3(0.3, 0.55, 0.15));
	col = mix(vec3(grey), col, saturation);
	col = (col - 0.5) * contrast + 0.5;
	col *= tint;
	if (steps > 0.0) {
		float v = max(col.r, max(col.g, col.b));
		float stepped = (floor(v * steps) + 0.5) / steps;
		col *= mix(1.0, stepped / max(v, 0.001), 0.85);
	}
	vec2 off = (UV - 0.5) * vec2(1.0, 0.8);
	col = mix(col, vignette_col, smoothstep(0.35, 0.95, length(off) * 1.5) * vignette);
	COLOR = vec4(clamp(col, 0.0, 1.0), 1.0);
}
