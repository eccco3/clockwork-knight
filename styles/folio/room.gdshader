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
// The bake's lightness, as log2 of its luminance, where the shade begins, where it is deepest and where the pool
// of lamplight begins, and the pool's tone.
uniform vec3 levels = vec3(-1.9, -5.0, 0.7);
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

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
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
		// a little blurred, so that the steps follow the light's broad shape and not the bake's grain
		vec3 at = vec3(UV2 * baked_rect.zw + baked_rect.xy, baked_slice);
		vec2 texel = 1.2 / vec2(textureSize(baked, 0).xy);
		vec3 light = texture(baked, at).rgb * 0.36;
		light += (texture(baked, at + vec3(texel.x, texel.y, 0.0)).rgb + texture(baked, at + vec3(-texel.x, -texel.y, 0.0)).rgb
			+ texture(baked, at + vec3(texel.x, -texel.y, 0.0)).rgb + texture(baked, at + vec3(-texel.x, texel.y, 0.0)).rgb) * 0.16;
		lv = log2(max(dot(light, vec3(0.3, 0.59, 0.11)), 1e-5));
	}
	float e = max(fwidth(lv) * 0.6, 0.002);
	float lit = smoothstep(levels.x - e, levels.x + e, lv);
	float pooled = smoothstep(levels.z - e, levels.z + e, lv);
	float dark = clamp((levels.x - lv) / (levels.x - levels.y), 0.0, 1.0) * (1.0 - lit);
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
