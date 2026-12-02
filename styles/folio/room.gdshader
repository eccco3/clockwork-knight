// Folio's great hall: every surface flat paint, its tone drawn from the hall's baked lamps. The shader reads the
// bake itself (styles/folio/hall.gd hands it the lightmap and each mesh its place in it; the renderer's own use of
// it is off) and steps it, as a painter would, into a warm pool under the lamps, the lit paper, and one soft
// blue shade the pen hatches deeper as the bake darkens, crossing in the darkest corners. The strokes lie along
// the world's planes, chosen by the way the surface faces. Only two live lights reach the paint: the hearth's,
// in two flat warm steps that swell and shrink as it flickers and stop at whatever shadows it, and each
// chandelier's cancelling pair (scripts/hall.gd), coloured blue by the dresser, whose difference is a figure's
// shadow on the floor, drawn as shade and hatched. Parts go to the lens in the roughness as figure.gdshader says.
shader_type spatial;
render_mode ambient_light_disabled;

#include "res://styles/folio/ink.gdshaderinc"

uniform vec3 colour : source_color = vec3(1.0);
// How the mesh's vertex colours count: 0 not at all, 1 as a tint of `colour`, 2 as the colour itself in sRGB,
// muted, 3 as the colour itself in linear, muted.
uniform int points = 0;
// A woven or painted pattern that is the colour itself, muted.
uniform sampler2D pattern : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool patterned = false;
uniform float part = 0.5;
uniform vec2 limiter = vec2(0.25, 0.18);
// Paint lit from within, as wax is.
uniform float glow = 0.0;
// Embers: the share of the surface that glows, read from `embers_tex` at `embers_scale` along its planes.
uniform sampler2D embers_tex : hint_default_black, repeat_enable, filter_linear_mipmap;
uniform float embers = 0.0;
uniform float embers_scale = 1.0;
uniform vec3 ember : source_color = vec3(0.96, 0.56, 0.24);
uniform vec3 ember_hot : source_color = vec3(0.99, 0.86, 0.52);
// The bake, and where in it each mesh lies (a mesh with no slice is lit).
uniform sampler2DArray baked : source_color, filter_linear, repeat_disable;
instance uniform vec4 baked_rect = vec4(0.0, 0.0, 1.0, 1.0);
instance uniform float baked_slice = -1.0;
// The lamps' light with nothing in its way, which styles/folio/lamplight.gdshader draws and hall.gd places: a
// sheet of the hall's level slices, `lamp_across` to a row, `lamp_cells` cells of `lamp_cell` metres each way
// from `lamp_from`.
uniform sampler2D lamplight : hint_default_transparent, filter_linear, repeat_disable;
uniform vec3 lamp_from;
uniform vec3 lamp_cell = vec3(1.0);
uniform vec3 lamp_cells = vec3(1.0);
uniform float lamp_across = 1.0;
// That light on a surface, as its log2, where the lit paper begins and where the pool does.
uniform vec2 lamp_steps = vec2(-2.1, -1.4);
// The windows' daylight, falling from above on whatever faces up.
uniform float daylight = 0.3;
// The bake's lightness, as log2 of its luminance, below which the lamps are shut off, and where the hatching
// begins and is deepest; then the pool's tone.
uniform vec3 levels = vec3(-3.2, -1.9, -5.0);
uniform vec3 pool : source_color = vec3(1.0, 0.95, 0.84);
uniform float pool_lift = 1.06;
uniform float deepens = 0.16;
// The hearth's live light: the reach (its brightest channel times its attenuation) where the faint and the
// strong step begin, and the tone they lay.
uniform vec2 fire_steps = vec2(0.3, 1.6);
uniform vec3 hearth : source_color = vec3(1.0, 0.86, 0.66);
// How much of a chandelier pair's reach makes its shadow whole.
uniform float shadow_gain = 4.0;

varying vec3 world;
varying vec3 faces;
varying vec3 painted;
varying float hatched;

vec3 to_srgb(vec3 c) {
	return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
}

vec3 to_linear(vec3 c) {
	return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
}

// A colour drawn toward the style's muted middle, as styles/folio.gd's _muted() does, in sRGB.
vec3 muted(vec3 srgb) {
	float v = max(srgb.r, max(srgb.g, srgb.b));
	return mix(vec3(v), srgb, 0.6) * (mix(v, 0.75, 0.6) / max(v, 0.001));
}

// 0 below `edge`, 1 above it, the step one pixel wide.
float cut(float edge, float x) {
	float w = max(fwidth(x), 1e-4);
	return smoothstep(edge - w, edge + w, x);
}

// The lamps' light at `p` in the world: its net flow along x, y and z, and the whole of it.
vec4 lamps_at(vec3 p) {
	vec3 c = clamp((p - lamp_from) / lamp_cell, vec3(0.5), lamp_cells - 0.5);
	float level = c.y - 0.5;
	float below = floor(level);
	float above = min(below + 1.0, lamp_cells.y - 1.0);
	vec2 sheet = vec2(textureSize(lamplight, 0));
	vec4 l = mix(
		textureLod(lamplight, (vec2(mod(below, lamp_across), floor(below / lamp_across)) * lamp_cells.xz + c.xz) / sheet, 0.0),
		textureLod(lamplight, (vec2(mod(above, lamp_across), floor(above / lamp_across)) * lamp_cells.xz + c.xz) / sheet, 0.0),
		level - below);
	return vec4(2.0 * l.rgb - l.a, l.a);
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	faces = MODEL_NORMAL_MATRIX * NORMAL;
}

void fragment() {
	vec3 base = colour;
	if (points == 1) {
		base *= COLOR.rgb;
	} else if (points == 2) {
		base = to_linear(muted(COLOR.rgb));
	} else if (points == 3) {
		base = to_linear(muted(to_srgb(COLOR.rgb)));
	}
	if (patterned) {
		base *= to_linear(muted(to_srgb(texture(pattern, UV).rgb)));
	}

	vec3 facing = abs(cross(dFdx(world), dFdy(world)));
	vec2 surface = facing.x > max(facing.y, facing.z) ? world.zy : facing.y > facing.z ? world.xz : world.xy;
	float turn = facing.x > max(facing.y, facing.z) ? 0.0 : facing.y > facing.z ? 0.5 : 1.0;
	strokes = pen(surface, turn, VIEWPORT_SIZE);
	veil = hazed(length(VERTEX));
	blur = 0.0;

	float lv = -2.0;
	if (baked_slice >= 0.0) {
		vec3 light = texture(baked, vec3(UV2 * baked_rect.zw + baked_rect.xy, baked_slice)).rgb;
		lv = log2(max(dot(light, vec3(0.3, 0.59, 0.11)), 1e-5));
	}
	vec4 lamps = lamps_at(world);
	float lamp = log2(max(0.25 * lamps.w + 0.5 * dot(normalize(faces), lamps.xyz + vec3(0.0, daylight, 0.0)), 1e-4));
	float lit = cut(lamp_steps.x, lamp) * cut(levels.x, lv);
	float pooled = cut(lamp_steps.y, lamp);
	float dark = clamp((levels.y - lv) / (levels.y - levels.z), 0.0, 1.0) * (1.0 - lit);
	vec3 tone = mix(shade * (1.0 - deepens * dark), mix(vec3(1.0), pool * pool_lift, pooled), lit);
	float hatch = inked(dark, strokes);

	float glowing = 0.0;
	if (embers > 0.0) {
		float n = texture(embers_tex, surface * embers_scale).r;
		glowing = smoothstep(1.0 - embers, 1.0 - embers + 0.02, n);
		float hot = smoothstep(1.0 - embers * 0.4, 1.0 - embers * 0.4 + 0.02, n);
		tone = mix(tone, vec3(0.0), glowing);
		hatch *= 1.0 - glowing;
		EMISSION = mix(ember, ember_hot, hot) * glowing;
	}

	painted = tone * (1.0 - hatch);
	hatched = hatch;
	ALBEDO = base * (1.0 - veil);
	EMISSION += (base * painted * (1.0 + glow) + ink * hatch) * (1.0 - veil) + paper * veil;
#ifdef BANDS
	{
		float v = BANDS;
		float b = floor(v);
		vec3 col = b < -4.0 ? vec3(0.0, 0.0, 0.15) : b < -3.0 ? vec3(0.0, 0.0, 0.6) : b < -2.0 ? vec3(0.0, 0.3, 1.0) : b < -1.0 ? vec3(0.0, 0.8, 0.8) : b < 0.0 ? vec3(0.0, 0.7, 0.0) : b < 1.0 ? vec3(0.9, 0.9, 0.0) : b < 2.0 ? vec3(1.0, 0.5, 0.0) : vec3(1.0, 0.0, 0.0);
		EMISSION = col * (fract(v) < 0.5 ? 0.6 : 1.0);
		ALBEDO = vec3(0.0);
	}
#endif
	vec3 nx = dFdx(NORMAL);
	vec3 ny = dFdy(NORMAL);
	ROUGHNESS = sqrt(max(part * part - min(2.0 * limiter.x * (dot(nx, nx) + dot(ny, ny)), limiter.y), 0.0));
}

void light() {
	vec3 c = LIGHT_IS_DIRECTIONAL ? vec3(0.0) : LIGHT_COLOR;
	float sgn = c.r + c.g + c.b < 0.0 ? -1.0 : 1.0;
	c = abs(c);
	float reach = max(c.r, max(c.g, c.b)) * ATTENUATION;
	if (c.b > c.r) {
		// a chandelier's pair: lit, the two cancel; in a figure's shadow the paint falls to the shade, hatched
		float w = sgn * clamp(reach * shadow_gain, 0.0, 1.0);
		float h = inked(0.6, strokes);
		vec3 to = min(shade * (1.0 - deepens * 0.6) * (1.0 - h), painted);
		DIFFUSE_LIGHT += w * (painted - to);
		SPECULAR_LIGHT -= w * ink * max(h - hatched, 0.0) * (1.0 - veil);
	} else if (c.g < c.r * 0.62) {
		// the hearth: two flat warm steps on what faces it
		reach *= step(0.05, dot(NORMAL, LIGHT));
		float fe = max(fwidth(reach) * 0.6, 0.002);
		float faint = smoothstep(fire_steps.x - fe, fire_steps.x + fe, reach);
		float strong = smoothstep(fire_steps.y - fe, fire_steps.y + fe, reach);
		DIFFUSE_LIGHT += faint * (hearth * (0.92 + 0.2 * strong) - painted);
		SPECULAR_LIGHT -= faint * ink * hatched * (1.0 - veil);
	}
}
