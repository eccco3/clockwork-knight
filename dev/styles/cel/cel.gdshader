shader_type spatial;
render_mode ambient_light_disabled;
// Cel shading for one directional light, in the mesh's vertex colours: the light is cut into `bands` flat tones
// at `edge`, each `spread` further into the light, their borders `soft` wide. A tone is the colour times a tint
// between `shade` and `lit`, plus `shade_add` in the dark, so shadows can turn in hue instead of only darkening.
// `rim` is a band of light at grazing angles: rim_lit 1 keeps it to the lit side, -1 to the shaded side.
// `hatch` draws pen strokes over the shade, anchored to the surface's UV in metres so they stay put in motion.
// On the ground, `patch_tint` paints hard-edged patches out to `patch_reach` metres. Parts marked flat (UV2.y) keep their colour unlit, `flat_gain` times as bright, so they can bloom.

uniform vec3 tint : source_color = vec3(1.0);
uniform int bands = 2;
uniform float edge = 0.05;
uniform float spread = 0.45;
uniform float soft = 0.01;
uniform vec3 lit : source_color = vec3(1.0);
uniform vec3 shade : source_color = vec3(0.5);
uniform vec3 shade_add : source_color = vec3(0.0);
uniform vec3 rim : source_color = vec3(0.0);
uniform float rim_at = 0.65;
uniform float rim_lit = 0.0;
uniform float hatch = 0.0;
uniform float hatch_pitch = 0.05;
uniform vec3 hatch_ink : source_color = vec3(0.05);
uniform bool ground = false;
uniform vec3 patch_tint : source_color = vec3(1.0);
uniform float patch_size = 3.0;
uniform float patch_share = 0.45;
uniform float patch_reach = 70.0;
uniform float flat_gain = 1.0;

varying vec3 world;
varying float strokes;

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

// Strokes `hatch_pitch` apart along `turn`, wandering and breaking off; where they would crowd closer than a
// few pixels they give way to their even tone.
float pen(vec2 uv, float turn, float share) {
	vec2 a = vec2(cos(turn), sin(turn));
	float across = dot(uv, vec2(-a.y, a.x)) / hatch_pitch + (noise2(uv * 0.35 / hatch_pitch) - 0.5) * 1.6;
	float along = dot(uv, a) / hatch_pitch;
	float broken = step(0.22, noise2(vec2(along * 0.22, floor(across) * 7.3)));
	float w = fwidth(across);
	float line = (1.0 - smoothstep(share - w, share + w, abs(fract(across) - 0.5) * 2.0)) * broken;
	return mix(line, share * 0.78, smoothstep(0.35, 0.7, w));
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 base = pow(COLOR.rgb, vec3(2.2)) * tint;
	if (ground) {
		float n = noise2(world.xz / patch_size) * 0.65 + noise2(world.xz / patch_size * 2.7 + 9.0) * 0.35;
		base *= mix(vec3(1.0), patch_tint, step(1.0 - patch_share, n) * smoothstep(patch_reach, patch_reach * 0.5, length(world.xz)));
	}
	strokes = hatch > 0.0 ? pen(ground ? world.xz : UV, 0.7, 0.42) : 0.0;
	ALBEDO = base * (1.0 - UV2.y);
	EMISSION = base * UV2.y * flat_gain;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		float sun = smoothstep(0.5 - soft * 4.0, 0.5 + soft * 4.0, ATTENUATION);
		float q = dot(NORMAL, LIGHT) * sun - (1.0 - sun);
		float v = 0.0;
		for (int k = 0; k < bands - 1; k++) {
			float at = edge + spread * float(k);
			v += smoothstep(at - soft, at + soft, q);
		}
		v /= float(max(bands - 1, 1));
		float inked = strokes * hatch * (1.0 - v);
		DIFFUSE_LIGHT += mix(mix(shade, lit, v), hatch_ink, inked);
		float graze = smoothstep(rim_at - 0.02, rim_at + 0.02, 1.0 - dot(NORMAL, VIEW));
		graze *= rim_lit >= 0.0 ? mix(1.0, v, rim_lit) : mix(1.0, 1.0 - v, -rim_lit);
		SPECULAR_LIGHT += (shade_add * (1.0 - v) * (1.0 - inked) + rim * graze) * (1.0 - UV2.y);
	}
}
