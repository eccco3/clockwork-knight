// Folio's pen, ink and paper, shared by every shader that lights a surface. Paint is flat, in two tones: lit, and
// one soft shade keyed to deep blue that falls wherever the sun turns away or is shut off. Into the shade a pen
// hatches strokes laid along the surface's own coordinates, so they hold to the surface as things move: they
// swell from nothing at the shade's edge to full nibs in the deepest of it, where a second set crosses them,
// and they break off and taper as a hand's strokes do. Every other stroke drops out wherever they would crowd
// closer than `spacing` pixels, and shorter ones come in between wherever they would part wider than twice that,
// so that every surface is hatched as densely on the page, a far one without blotting and a near one without
// thinning to a net. The haze of distance is the paper showing through.
//
// A shader sets `strokes` from pen() in fragment(), given the surface's coordinates in metres, `veil` from hazed()
// for its distance and `blur` from blurred(); light() then calls sunlit() for the sun and lamplit() for any other
// light.

// What paint in shade is multiplied by, the ink, and the paper the haze fades to.
uniform vec3 shade : source_color = vec3(0.62, 0.67, 0.84);
uniform vec3 ink : source_color = vec3(0.10, 0.11, 0.19);
uniform vec3 paper : source_color = vec3(0.92, 0.90, 0.82);
// The way to the sun, in the world.
uniform vec3 sun_way = vec3(0.0, 1.0, 0.0);
// Where the shade begins as a surface turns from the sun (its normal's dot with the sun) and the least softness
// of its edge, which is otherwise a pixel wide.
uniform float terminator = 0.04;
uniform float soft = 0.006;
// The hatching: metres between strokes, their slant in radians, the widest nib in pixels at 1080 lines, the
// fewest pixels between strokes, and how much of the paint the ink hides.
uniform float pitch = 0.03;
uniform float slant = 0.9;
uniform float nib = 1.6;
uniform float spacing = 5.0;
uniform float opaque = 0.88;
// How fast the haze thickens with distance, and from how far it begins.
uniform float thickens = 0.0055;
uniform float clear = 12.0;

varying float veil;
// Each set of strokes: how many pixels (at 1080 lines) the nearest stroke's middle lies off, and how much of
// it the pen laid down there.
varying vec4 strokes;
// How much a surface's facing toward the sun changes across a pixel.
varying float blur;

// How much the facing toward the sun of a surface whose view-space normal is `normal` changes across a pixel.
float blurred(vec3 normal, mat4 view) {
	return fwidth(dot(normal, normalize((view * vec4(sun_way, 0.0)).xyz)));
}

float hash11(float n) {
	return fract(sin(n * 91.3458) * 47453.5453);
}

// How far the hand swerves, `along` it, from the line at whole coordinate `k` across a set of strokes: a lean of
// its own and a slow waver.
float swerve(float k, float along, float seed) {
	float j = hash11(k * 1.618 + seed);
	return (j - 0.5) * 0.3 + sin(along * (0.09 + 0.05 * j) + j * 6.28) * 0.1;
}

// The nearest of a set of strokes slanting at `turn` through surface coordinates `p` (metres), which change by `dx`
// and `dy` across a pixel, as (pixels off its middle, how much of it is laid down there). `seed` sets this set's
// strokes apart. A stroke runs along a line of the coordinate across the set, warped by the hand's swerves eased
// from one whole line to the next, so that finer strokes laid between whole ones keep their courses.
vec2 stroke_set(vec2 p, vec2 dx, vec2 dy, float turn, float seed, float to_px) {
	vec2 a = vec2(cos(turn), sin(turn));
	vec2 b = vec2(-a.y, a.x);
	float along = dot(p, a) / pitch;
	float straight = dot(p, b) / pitch;
	float i = floor(straight);
	float t = straight - i;
	float w0 = swerve(i, along, seed);
	float w1 = swerve(i + 1.0, along, seed);
	float across = straight - mix(w0, w1, t * t * (3.0 - 2.0 * t));
	float per_px = max(length(vec2(dot(dx, b), dot(dy, b))) / pitch, 1e-5);
	float lod = max(log2(per_px * spacing), -4.0);
	float level = floor(lod);
	float step_ = exp2(level);
	float n = floor(across / step_ + 0.5);
	float k = n * step_;
	float j = hash11(k * 1.618 + seed);
	float off = abs(across - k) / (per_px * abs(1.0 - (w1 - w0) * 6.0 * t * (1.0 - t)));
	// strokes that are odd at this level fade out on the way to the next
	float kept = mod(n, 2.0) > 0.5 ? 1.0 - fract(lod) : 1.0;
	// a stroke is a run of dashes, each pressed in the middle and lifted at its ends, shorter as the stroke is finer
	// than the whole ones; now and then one is skipped
	float born = level < 0.0 && n != 0.0 ? exp2(min(level + float(findLSB(int(n))), 0.0)) : 1.0;
	float run = along / (born * (6.0 + 7.0 * j)) + j * 13.0;
	float dash = floor(run);
	float f = fract(run);
	float lift = 0.05 + 0.14 * hash11(dash * 3.1 + k);
	float pressed = smoothstep(0.0, 0.1, f - lift) * smoothstep(1.0, 0.86, f) * step(0.1, hash11(dash * 7.7 + k * 1.3 + seed));
	return vec2(off * to_px, kept * pressed * (0.75 + 0.25 * hash11(dash + k * 0.37)));
}

// The pen's two sets of strokes over surface coordinates `p`, in metres, as `strokes` holds them; `turn` slants
// them further.
vec4 pen(vec2 p, float turn, vec2 viewport) {
	vec2 dx = dFdx(p);
	vec2 dy = dFdy(p);
	float to_px = 1080.0 / viewport.y;
	return vec4(stroke_set(p, dx, dy, slant + turn, 0.0, to_px), stroke_set(p, dx, dy, slant + turn + 1.25, 17.0, to_px));
}

// How much of the haze lies over a thing `far` metres off.
float hazed(float far) {
	return 1.0 - exp(-thickens * max(far - clear, 0.0));
}

// How much ink the strokes `s` lay where the shade is `dark`, 0 at its edge to 1 at its deepest.
float inked(float dark, vec4 s) {
	float w1 = nib * 0.5 * smoothstep(0.0, 0.6, dark);
	float w2 = nib * 0.42 * smoothstep(0.55, 1.0, dark);
	float c1 = s.y * clamp(w1 + 0.5 - s.x, 0.0, 1.0) * min(w1 * 2.0, 1.0);
	float c2 = s.w * clamp(w2 + 0.5 - s.z, 0.0, 1.0) * min(w2 * 2.0, 1.0);
	return max(c1, c2) * opaque;
}

// The sun on a surface facing it by `facing` (-1 to 1) and reached by it by `reached` (0 in shadow), hatched by
// strokes `s` and hazed by `hazes`: the paint's tone into `diffuse` and the hatching's ink into `specular`.
// `deepens` darkens the shade toward its core.
void sunlit(float facing, float reached, float deepens, vec4 s, float hazes, inout vec3 diffuse, inout vec3 specular) {
	float lit = min(facing, mix(terminator - 0.32, 1.0, reached));
	float edge = max(blur * 0.75, soft);
	float tone = smoothstep(terminator - edge, terminator + edge, lit);
	float dark = smoothstep(terminator + edge, terminator - 0.65, lit);
	float hatch = inked(dark, s);
	diffuse += mix(shade * (1.0 - deepens * dark), vec3(1.0), tone) * (1.0 - hatch);
	specular += ink * hatch * (1.0 - hazes);
}

// A blast's lamp, `colour` (as LIGHT_COLOR brings it) reaching by `reaches`, in two flat steps: a faint one as far
// as it reaches and a strong one close by. Every other light, such as the knight's warm fill, is left out: the
// light is all drawn.
void lamplit(vec3 colour, float reaches, inout vec3 diffuse) {
	if (colour.g < max(colour.r, colour.b) * 1.4) {
		return;
	}
	vec3 light = colour * reaches;
	float much = max(light.r, max(light.g, light.b));
	diffuse += much > 0.0001 ? light / much * (smoothstep(0.1, 0.12, much) * 0.1 + smoothstep(0.5, 0.56, much) * 0.3) : vec3(0.0);
}
