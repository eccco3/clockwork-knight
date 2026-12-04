// The needles' black steam as Folio draws it, on the strip shaders/steam.gdshaderinc lays out: a pen line that
// comes off the needle's end in its black and beads into round puffs, `apart` metres apart along the needle's
// flight and each its own size, that pale toward `thinned` and shrink away to nothing as it lingers. Nothing is
// blended, so the lens inks round it as it inks round a blast's puffs, and the haze of distance lies on it as on the
// figures.
shader_type spatial;
render_mode unshaded, cull_disabled, skip_vertex_transform, shadows_disabled, fog_disabled;

#include "res://shaders/steam.gdshaderinc"
#include "res://styles/folio/ink.gdshaderinc"

uniform vec3 black : source_color = vec3(0.012, 0.012, 0.02);
uniform vec3 thinned : source_color = vec3(0.17, 0.23, 0.42);
uniform float part = 0.5;
uniform float apart = 0.05;

float puff_hash(float k) {
	return fract(sin(k * 127.1 + 3.7) * 43758.5453);
}

void fragment() {
	float swell = steam_swell();
	float along = dot(world, way) / apart;
	bool inside = abs(out_) < swell * (1.0 - smoothstep(0.05, 0.5, life));
	for (float k = floor(along) - 1.0; k <= floor(along) + 1.0; k += 1.0) {
		float h = puff_hash(k);
		vec2 off = vec2((along - k - 0.5 - (fract(h * 3.17) - 0.5) * 0.5) * apart, out_ - (h - 0.5) * 0.4 * swell);
		inside = inside || length(off) < swell * (1.0 - life * life) * (0.45 + 0.6 * fract(h * 7.31));
	}
	if (life < 0.0 || life >= 1.0 || !inside) {
		discard;
	}
	ALBEDO = mix(mix(black, thinned, smoothstep(0.1, 0.9, life)), paper, hazed(length(VERTEX)));
	ROUGHNESS = part;
}
