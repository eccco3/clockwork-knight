// Cel paint for everything drawn rather than painted: figures, towers, missiles. A point brings its lit colour
// (square root of linear) with its outline's weight in alpha, the kind of paint in UV x and its lean toward shade
// in UV y, and in UV2 how it shines and how it shades deeper in its creases (tools/anime/jjk/kit.py).
//
// Two tones meet on one hard edge, the shade a cold indigo; creases sink into a third, deeper tone. A hard rim
// stands on the edges turned toward the moon (cold cyan) and on those turned toward the red glow low on the far
// horizon (`ember`); lacquer, brass and hair take a hard white streak. All of it comes from the point's own normal
// and two fixed lights, so a tone holds on the figure as it moves. A blast floods the side it faces with its own
// colour, and `ash` eats a figure away into black flakes as it is exorcised.
shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled;

uniform vec3 moon = vec3(0.4, 0.7, 0.6);
uniform vec3 ember = vec3(-0.4, 0.15, -0.9);
uniform vec3 lit_tint : source_color = vec3(0.92, 0.94, 1.0);
uniform vec3 shade_tint : source_color = vec3(0.56, 0.52, 0.80);
uniform vec3 deep_tint : source_color = vec3(0.34, 0.28, 0.56);
uniform vec3 cold : source_color = vec3(0.45, 0.95, 1.0);
uniform vec3 warm : source_color = vec3(1.0, 0.16, 0.20);
uniform float rim = 0.32;
uniform float warm_rim = 0.26;
uniform float rim_glow = 1.6;
uniform float glow = 2.6;
uniform vec4 flash = vec4(0.0, -100.0, 0.0, 0.0);
uniform vec3 flash_colour : source_color = vec3(0.62, 0.48, 1.0);
uniform vec3 ink : source_color = vec3(0.03, 0.02, 0.06);
instance uniform vec3 tint : source_color, instance_index(0) = vec3(1.0);
instance uniform float ash : instance_index(1) = 0.0;

varying vec3 normal_w;
varying vec3 place_w;
varying vec3 place_m;

float hash(vec3 p) {
	p = fract(p * 0.3183099 + 0.1);
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float flakes(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	normal_w = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
	place_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	place_m = VERTEX;
}

void fragment() {
	if (ash > 0.0) {
		float eaten = flakes(place_m * 26.0) * 0.6 + flakes(place_m * 7.0) * 0.4 + place_m.y * 0.25;
		if (eaten < ash * 1.6 - 0.2) {
			discard;
		}
	}
	vec3 base = COLOR.rgb * COLOR.rgb;
	float kind = UV.x;
	float lean = UV.y * 2.0 - 1.0;
	float shine = UV2.x;
	float crease = UV2.y;
	vec3 n = normalize(normal_w) * (FRONT_FACING ? 1.0 : -1.0);
	vec3 eye = normalize(CAMERA_POSITION_WORLD - place_w);
	float turn = dot(n, moon) + lean + (kind < 0.225 ? 0.2 : 0.28);
	float soft = fwidth(turn) * 0.75 + 0.0005;
	float lit = smoothstep(-soft, soft, turn);
	float sunk = smoothstep(-soft, soft, crease - 0.5 - dot(n, moon) * 0.35);
	vec3 paint = base;
	if (kind < 0.475) {
		vec3 shade = mix(shade_tint, deep_tint, sunk);
		paint = base * tint * mix(shade, lit_tint, lit);
		vec3 half_way = normalize(moon + eye);
		float streak = dot(n, half_way) - (1.0 - shine * 0.045);
		float hard = fwidth(streak) * 0.75 + 0.0005;
		vec3 gleam = max(base * 1.8 * lit_tint, vec3(0.30, 0.40, 0.62));
		paint = mix(paint, gleam, smoothstep(-hard, hard, streak) * step(0.01, shine) * (0.45 + 0.55 * lit));
	} else if (kind > 0.725) {
		paint = base * glow;
	}
	if (kind < 0.725) {
		float edge = 1.0 - max(dot(n, eye), 0.0);
		vec3 level = normalize(vec3(moon.x, 0.0, moon.z));
		float to_cold = dot(n, normalize(level + vec3(0.0, 0.45, 0.0)));
		float to_warm = dot(n, normalize(ember));
		float cold_edge = step(1.0 - rim * smoothstep(0.05, 0.7, to_cold), edge) * step(0.05, to_cold);
		float warm_edge = step(1.0 - warm_rim * smoothstep(0.1, 0.8, to_warm), edge) * step(0.1, to_warm);
		paint = mix(paint, warm * rim_glow, warm_edge * (1.0 - cold_edge));
		paint = mix(paint, cold * rim_glow, cold_edge);
		vec3 to_flash = flash.xyz - place_w;
		float near = flash.w / (1.0 + dot(to_flash, to_flash) * 0.03);
		float lights = step(0.2, dot(n, normalize(to_flash))) * step(0.1, near);
		paint = mix(paint, flash_colour * (1.0 + near), lights * min(near * 1.2, 0.8));
	}
	if (ash > 0.0) {
		float eaten = flakes(place_m * 26.0) * 0.6 + flakes(place_m * 7.0) * 0.4 + place_m.y * 0.25;
		paint = mix(paint, ink, min(1.0 - smoothstep(ash * 1.6 - 0.2, ash * 1.6 - 0.05, eaten) + 0.35, 1.0));
	}
	ALBEDO = paint;
}
