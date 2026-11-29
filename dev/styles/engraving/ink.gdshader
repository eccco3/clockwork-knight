shader_type spatial;
render_mode specular_disabled, ambient_light_disabled;
// Shade drawn in ink lines instead of tone, for one directional light. It writes how much of the paper shows:
// white is bare paper, the vertex colour a wash, above one is white heightening; plate.gdshader lays that on
// the sheet. mode 0 engraves lines round the form (across UV.y) that swell with the shade and cross in the dark;
// mode 1 cuts a woodcut's few coarse bands; mode 2 hatches straight pen strokes across the screen and heightens
// the lights in white. shade scales how dark it draws and dim is the light left in shadow. On the ground the
// lines are sections across the hill, lifted by its height.

uniform int mode = 0;
uniform float pitch = 0.02;
uniform float pixels = 6.0;
uniform float wash = 0.0;
uniform float local = 0.6;
uniform float shade = 1.0;
uniform float dim = 0.16;
uniform float white = 0.0;
uniform float gain = 1.0;
uniform bool ground = false;
uniform vec2 across = vec2(0.57, 0.82);
uniform float lift = 2.2;
uniform vec3 ink : source_color = vec3(0.05, 0.04, 0.04);

varying vec3 world;
varying vec3 tint;
varying float seed;
varying float unshaded;
varying vec2 form;
varying vec2 form_w;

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

// Lines inked `share` of the way to their neighbours, kept between `pixels` and twice that apart whatever the
// distance: where they would crowd, every other line thins away and the rest thicken to keep the tone, as an
// engraver spaces lines wider on what is far; where they would gape, new lines swell in between.
float rule(float at, float w, float share, float rough) {
	float lod = log2(max(w * pixels, 0.0001));
	float octave = exp2(floor(lod));
	float x = at / octave;
	float odd = mod(floor(x + 0.5), 2.0);
	float soft = w / octave * 1.5;
	float kept = min(share * (1.0 + fract(lod) * (1.0 - 2.0 * odd)), 1.9);
	kept = mix(kept, -2.0 * soft, step(share, 0.0));
	return 1.0 - smoothstep(kept - soft, kept + soft, 1.0 - abs(fract(x) - 0.5) * 2.0 + rough);
}

// Pen strokes `pixels` apart at `turn` radians across the screen, each breaking off here and there.
float strokes(vec2 px, float turn, float share) {
	vec2 a = vec2(cos(turn), sin(turn));
	float along = dot(px, a);
	float over = dot(px, vec2(-a.y, a.x)) / pixels + noise2(vec2(along * 0.012, turn * 7.0)) * 0.5;
	float gaps = step(0.22, noise2(vec2(along * 0.02 + turn * 3.0, floor(over) * 5.7)));
	float d = abs(fract(over) - 0.5) * 2.0;
	return (1.0 - smoothstep(share - 0.25, share + 0.25, d)) * gaps;
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	tint = pow(COLOR.rgb, vec3(2.2));
	seed = UV2.x;
	unshaded = UV2.y;
	form = UV;
	if (ground) {
		form = vec2(dot(world.xz, vec2(across.y, -across.x)), dot(world.xz, across) + world.y * lift);
	}
	form /= pitch;
	form_w = fwidth(form);
	ALBEDO = vec3(1.0);
	ROUGHNESS = 1.0;
}

void light() {
	float lit = clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION;
	float tone = (dim + (1.0 - dim) * lit) * mix(1.0, dot(tint, vec3(0.3, 0.59, 0.11)), local);
	float dark = (1.0 - tone) * shade;
	float inked = 0.0;
	float heighten = 0.0;
	if (mode == 0) {
		inked = rule(form.y, form_w.y, min(dark * 1.15 - 0.2, 0.9), 0.0);
		inked = max(inked, rule(form.x, form_w.x, min((dark - 0.52) * 1.5, 0.7), 0.0));
		inked = max(inked, rule((FRAGCOORD.x + FRAGCOORD.y) / 5.0, 0.2, min((dark - 0.8) * 2.5, 0.6), 0.0));
	} else if (mode == 1) {
		float chatter = (noise2(form * vec2(2.5, 11.0)) - 0.5) * 0.16;
		float share = (dark < 0.4 ? -1.0 : (dark < 0.7 ? 0.42 : 0.84));
		inked = rule(form.y, form_w.y, share, chatter);
	} else {
		float turn = 0.7 + (seed - 0.5) * 0.8;
		inked = strokes(FRAGCOORD.xy, turn, min((dark - 0.5) * 1.6, 0.6));
		inked = max(inked, strokes(FRAGCOORD.xy, turn + 1.25, min((dark - 0.72) * 2.0, 0.55)));
		heighten = strokes(FRAGCOORD.xy, turn - 0.45, min((lit - 0.48) * 1.5, 0.62)) * white;
	}
	vec3 under = mix(vec3(1.0), tint, wash);
	if (unshaded > 0.5) {
		DIFFUSE_LIGHT = tint * gain;
	} else {
		DIFFUSE_LIGHT = mix(under, ink, inked) + vec3(heighten);
	}
}
