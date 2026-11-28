shader_type spatial;
render_mode specular_disabled, ambient_light_disabled;
// Shade laid in washes for one directional light. It writes how much of the paper shows, for brush_post.gdshader
// to lay on the sheet: the vertex colour as a wash, thin in the light and fuller in the middle tone, then a glaze
// of another colour over the middle tone and the dark. The steps between tones wander like a wet edge, a dry
// brush leaves streaks of paper in the dark, and the brightest light is left bare. Saturated colours are laid
// fuller by `vivid`, so a monochrome take keeps its few spots of colour. `facing` below one shades less by how
// a surface faces the light than by what shadows fall on it.

uniform float wash_light = 0.3;
uniform float wash_mid = 0.7;
uniform float vivid = 0.0;
uniform vec3 glaze : source_color = vec3(0.1, 0.1, 0.13);
uniform float glaze_mid = 0.2;
uniform float glaze_deep = 0.7;
uniform float to_mid = 0.55;
uniform float to_deep = 0.2;
uniform float soft = 0.06;
uniform float ragged = 0.2;
uniform float dry = 0.0;
uniform float leave = 2.0;
uniform float gain = 1.0;
uniform float facing = 1.0;
uniform bool ground = false;

varying vec3 world;
varying vec3 tint;
varying float unshaded;
varying vec2 form;

float hash2(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float noise2(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash2(i), hash2(i + vec2(1, 0)), f.x), mix(hash2(i + vec2(0, 1)), hash2(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	tint = pow(COLOR.rgb, vec3(2.2));
	unshaded = UV2.y;
	form = (ground ? world.xz * 0.12 : UV + UV2.x * 7.0);
	ALBEDO = vec3(1.0);
	ROUGHNESS = 1.0;
}

void light() {
	float lit = mix(1.0, clamp(dot(NORMAL, LIGHT), 0.0, 1.0), facing) * ATTENUATION;
	float wander = (noise2(form * 9.0) * 0.6 + noise2(form * 31.0) * 0.4 - 0.5) * ragged;
	float mid = 1.0 - smoothstep(to_mid - soft, to_mid + soft, lit + wander);
	float deep = 1.0 - smoothstep(to_deep - soft, to_deep + soft, lit + wander);
	float chroma = max(tint.r, max(tint.g, tint.b)) - min(tint.r, min(tint.g, tint.b));
	float density = clamp(mix(wash_light, wash_mid, mid) + chroma * vivid, 0.0, 1.0);
	density *= 1.0 - smoothstep(leave - 0.05, leave + 0.05, lit + wander * 2.0);
	float streak = mix(1.0, smoothstep(0.25, 0.45, noise2(vec2(form.x * 8.0, form.y * 140.0))), dry);
	vec3 shown = mix(vec3(1.0), tint, density);
	shown *= mix(vec3(1.0), glaze, clamp(mid * glaze_mid + deep * (glaze_deep - glaze_mid), 0.0, 1.0) * streak);
	DIFFUSE_LIGHT = (unshaded > 0.5 ? tint * gain : shown);
}
