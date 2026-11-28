shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
// Matte paper or card in the mesh's vertex colours: fibres in its grain, each sheet a shade its own, light
// showing through from behind, flecks for kraft and ridges for corrugated board. Parts marked flat glow.

uniform vec3 tint : source_color = vec3(1.0);
uniform float grain = 0.3;
uniform float fibres = 45.0;
uniform float sheets = 0.07;
uniform float backlight = 0.25;
uniform float glow = 0.5;
uniform float flecks = 0.0;
uniform float ridges = 0.0;
uniform float ridge_pitch = 0.035;

varying vec3 at;

float hash(vec3 p) {
	p = fract(p * 0.3183099 + 0.1);
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float noise(vec3 x) {
	vec3 i = floor(x);
	vec3 f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec3 base = pow(COLOR.rgb, vec3(2.2)) * tint;
	float fibre = noise(at * vec3(fibres, fibres * 0.25, fibres)) * 0.6 + noise(at * fibres * 3.3) * 0.4;
	base *= 1.0 + (fibre - 0.5) * grain;
	base *= 1.0 + (UV2.x - 0.5) * sheets * 2.0;
	base *= 1.0 - flecks * step(0.86, noise(at * 190.0)) * 0.5;
	float ridge = sin(UV.x * 6.2832 / ridge_pitch);
	base *= 1.0 + ridges * 0.12 * ridge;
	ALBEDO = base;
	ROUGHNESS = 1.0;
	BACKLIGHT = base * backlight;
	EMISSION = base * glow * UV2.y;
}
