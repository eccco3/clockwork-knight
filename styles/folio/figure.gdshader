// Folio's figures and things: flat paint in the colour of a mesh's points, or in one `colour`, lit and hatched as
// styles/folio/ink.gdshaderinc says. The strokes follow the coordinates the mesh brings: its UV in metres round
// and along each form, as the style's own grinner has them (`grain` off), or the grain space of the realistic
// figures (`grain` on: UV and UV2.x, metres across the grain twice and along it), hatched on whichever of its
// planes the surface lies most nearly in. The part a surface belongs to goes into the roughness, as a points'
// alpha or `part`, from 0.45 to 0.95, for the lens to draw a line where one part meets another; it is written
// short by what the renderer's roughness limiter (`limiter`: its amount, 0 when it is off, and its limit) will
// add, so that what reaches the lens is the part's own number. `tint` varies one figure from the next.
shader_type spatial;
render_mode ambient_light_disabled;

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

void fragment() {
	vec3 base = (points ? COLOR.rgb : colour) * tint;
	vec2 surface = UV;
	float turn = 0.0;
	if (grain) {
		vec3 g = vec3(UV, UV2.x);
		vec3 facing = abs(cross(dFdx(g), dFdy(g)));
		surface = facing.x > max(facing.y, facing.z) ? g.yz : facing.y > facing.z ? g.zx : g.xy;
		turn = facing.x > max(facing.y, facing.z) ? 0.0 : facing.y > facing.z ? 0.5 : 1.0;
		if (paint_size.x > 0.0) {
			vec3 face = g - paint_origin;
			vec2 at = vec2(0.5 + face.x / (2.0 * paint_size.x), (paint_size.z - face.z) / (paint_size.z - paint_size.y));
			base *= mix(vec3(1.0), texture(paint_tex, at).rgb, smoothstep(-0.012, -0.024, face.y));
		}
	}
	strokes = pen(surface, turn, VIEWPORT_SIZE);
	veil = hazed(length(VERTEX));
	blur = blurred(NORMAL, VIEW_MATRIX);
	ALBEDO = base * (1.0 - glow) * (1.0 - veil);
	EMISSION = base * glow * (1.0 - veil) + paper * veil;
	vec3 nx = dFdx(NORMAL);
	vec3 ny = dFdy(NORMAL);
	float code = points ? COLOR.a : part;
	ROUGHNESS = sqrt(max(code * code - min(2.0 * limiter.x * (dot(nx, nx) + dot(ny, ny)), limiter.y), 0.0));
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		sunlit(dot(NORMAL, LIGHT), ATTENUATION, deepens, strokes, veil, DIFFUSE_LIGHT, SPECULAR_LIGHT);
	} else {
		lamplit(LIGHT_COLOR, ATTENUATION * (dot(NORMAL, LIGHT) * 0.4 + 0.6) / PI, DIFFUSE_LIGHT);
	}
}
