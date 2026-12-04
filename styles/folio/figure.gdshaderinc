// Folio's figures and things: flat paint in the colour of a mesh's points, or in one `colour`, lit and hatched as
// styles/folio/ink.gdshaderinc says. The strokes follow the coordinates the mesh brings: its UV in metres round
// and along each form, as the style's own grinner has them (`grain` off), or the grain space of the realistic
// figures (`grain` on: UV and UV2.x, metres across the grain twice and along it), hatched on whichever of its
// planes the surface lies most nearly in. The part a surface belongs to goes into the roughness, as a points'
// alpha or `part`, from 0.45 to 0.95, for the lens to draw a line where one part meets another; it is written
// short by what the renderer's roughness limiter (`limiter`: its amount, 0 when it is off, and its limit) will
// add, so that what reaches the lens is the part's own number. `tint` varies one figure from the next.
//
// With FACE defined (styles/folio/face.gdshader), a realistic face is lit as the egg of its broad form and an eye
// as its gaze: lit as sculpted, eyelids, nose and lips fold into lines and break the shade up. Paint and the iris
// draw the features. Only faces pay for it.
//
// With FADING defined (styles/folio/fading.gdshader), it is see-through by its `fade`, 0 not at all.
#include "res://styles/folio/ink.gdshaderinc"

uniform bool points = true;
uniform vec3 colour : source_color = vec3(1.0);
uniform float part = 0.5;
uniform bool grain = false;
uniform float glow = 0.0;
uniform float deepens = 0.12;
uniform vec2 limiter = vec2(0.25, 0.18);
// A face's paint, as the realistic knight wears it, laid over as shaders/knight_wood.gdshader does.
uniform sampler2D paint_tex : source_color, hint_default_white, repeat_disable;
uniform vec3 paint_origin = vec3(0.0);
uniform vec3 paint_size = vec3(0.0);
instance uniform vec3 tint : source_color = vec3(1.0);
#ifdef FADING
instance uniform float fade = 0.0;
#endif

#ifdef FACE
// The face's broad form, an egg's middle and half axes where its paint is placed (x to the figure's left, y back,
// z up, from paint_origin); none while its half axes are 0.
uniform vec3 form_middle = vec3(0.0);
uniform vec3 form_size = vec3(0.0);
// How much of its sculpting the face's light keeps, the lens seeing none of it, and whether its shade is hatched.
uniform float sculpted = 0.4;
uniform bool hatched = true;
// An eye's iris, as the angle it spans round the gaze, in `colour` on `white`, and the angle above the gaze where
// the upper lid rests, whose shade lies on the eye below it; none at 0. Its grain is the eyeball's.
uniform vec2 eye = vec2(0.0);
uniform vec3 white : source_color = vec3(0.93, 0.91, 0.85);

// The way the surface faces as the light falls on it.
varying vec3 lit_normal;
#define LIT_NORMAL lit_normal

// Direction `v` in the grain space `g` turned into view space, the grain being a rigid frame on its bone: the
// frame it changes along over a pixel is the one `vertex` changes along, turned.
vec3 viewed(vec3 v, vec3 g, vec3 vertex) {
	vec3 gx = dFdx(g);
	vec3 vx = dFdx(vertex);
	vec3 f1 = normalize(gx);
	vec3 f3 = normalize(cross(gx, dFdy(g)));
	vec3 e1 = normalize(vx);
	vec3 e3 = normalize(cross(vx, dFdy(vertex)));
	return e1 * dot(f1, v) + cross(e3, e1) * dot(cross(f3, f1), v) + e3 * dot(f3, v);
}
#else
#define LIT_NORMAL NORMAL
#endif

void fragment() {
	vec3 base = (points ? COLOR.rgb : colour) * tint;
	vec2 surface = UV;
	float turn = 0.0;
	bool plain = false;
#ifdef FACE
	lit_normal = NORMAL;
#endif
	if (grain) {
		vec3 g = vec3(UV, UV2.x);
		vec3 facing = abs(cross(dFdx(g), dFdy(g)));
		if (paint_size.x > 0.0) {
			vec3 face = g - paint_origin;
			vec2 at = vec2(0.5 + face.x / (2.0 * paint_size.x), (paint_size.z - face.z) / (paint_size.z - paint_size.y));
			base *= mix(vec3(1.0), texture(paint_tex, at).rgb, smoothstep(-0.012, -0.024, face.y));
#ifdef FACE
			if (form_size.x > 0.0) {
				vec3 form = (face - form_middle) / (form_size * form_size);
				facing = abs(form);
				NORMAL = normalize(viewed(form, g, VERTEX));
				lit_normal = normalize(mix(NORMAL, lit_normal, sculpted));
				plain = !hatched;
			}
#endif
		}
#ifdef FACE
		if (eye.x > 0.0) {
			vec3 d = normalize(g);
			float off_gaze = atan(length(d.xy), d.z);
			float aa = fwidth(off_gaze);
			base = mix(base, white * tint, smoothstep(eye.x - aa, eye.x + aa, off_gaze));
			float up = asin(clamp(d.y, -1.0, 1.0));
			base *= mix(vec3(1.0), shade, smoothstep(eye.y - 0.17 - aa, eye.y - 0.17 + aa, up));
			NORMAL = normalize(viewed(vec3(0.0, 0.0, 1.0), g, VERTEX));
			lit_normal = NORMAL;
			plain = !hatched;
		}
#endif
		surface = facing.x > max(facing.y, facing.z) ? g.yz : facing.y > facing.z ? g.zx : g.xy;
		turn = facing.x > max(facing.y, facing.z) ? 0.0 : facing.y > facing.z ? 0.5 : 1.0;
	}
	strokes = plain ? vec4(0.0) : pen(surface, turn, VIEWPORT_SIZE);
	veil = hazed(length(VERTEX));
	blur = blurred(LIT_NORMAL, VIEW_MATRIX);
	ALBEDO = base * (1.0 - glow) * (1.0 - veil);
	EMISSION = base * glow * (1.0 - veil) + paper * veil;
	vec3 nx = dFdx(NORMAL);
	vec3 ny = dFdy(NORMAL);
	float code = points ? COLOR.a : part;
	ROUGHNESS = sqrt(max(code * code - min(2.0 * limiter.x * (dot(nx, nx) + dot(ny, ny)), limiter.y), 0.0));
#ifdef FADING
	ALPHA = 1.0 - fade;
#endif
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		sunlit(dot(LIT_NORMAL, LIGHT), ATTENUATION, deepens, strokes, veil, DIFFUSE_LIGHT, SPECULAR_LIGHT);
	} else {
		lamplit(LIGHT_COLOR, ATTENUATION * (dot(LIT_NORMAL, LIGHT) * 0.4 + 0.6) / PI, DIFFUSE_LIGHT);
	}
}
