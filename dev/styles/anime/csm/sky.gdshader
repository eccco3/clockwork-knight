// The sky as the show paints it over open country: a clear, cool blue paling into haze at the horizon, and heaps
// of cumulus standing on the horizon, crisp at the edge, white where the sun reaches them and grey-blue in their
// shade and along their undersides, flat along their bases. A heap is puffs, each a ball seen from afar: `puffs`
// holds each one's azimuth and elevation in radians, its radius and its heap's base, which cuts it. A puff's
// sunlit side is cut hard where it turns from the sun, with a ragged edge. No sun disc.
shader_type sky;

uniform vec3 zenith : source_color = vec3(0.31, 0.52, 0.76);
uniform vec3 horizon : source_color = vec3(0.8, 0.83, 0.84);
uniform vec3 lit : source_color = vec3(0.98, 0.97, 0.93);
uniform vec3 shaded : source_color = vec3(0.67, 0.73, 0.81);
// Toward the sun, and the radians above the horizon under which the heaps sink into the haze.
uniform vec3 sun_way = vec3(0.0, 0.6, -0.8);
uniform float hazed = 0.1;
uniform vec4 puffs[128];
uniform int count = 0;
uniform float top = 0.7;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void sky() {
	vec3 d = EYEDIR;
	float el = asin(clamp(d.y, -1.0, 1.0));
	float az = atan(d.x, -d.z);
	vec3 colour = mix(horizon, zenith, pow(smoothstep(-0.02, 0.9, el), 0.55));
	if (el > -0.05 && el < top) {
		float best = -1.0;
		vec3 normal = vec3(0.0);
		// how high above its heap's base the nearest puff is here, in its radii
		float above = 0.0;
		float rag = noise(vec2(az, el) * 90.0) * 0.6 + noise(vec2(az, el) * 260.0) * 0.4;
		for (int k = 0; k < count; k++) {
			vec4 p = puffs[k];
			vec2 off = vec2(mod(az - p.x + PI, TAU) - PI, el - p.y);
			float r = p.z * (0.94 + 0.1 * rag);
			float in2 = r * r - dot(off, off);
			if (in2 > 0.0 && el > p.w) {
				float z = sqrt(in2);
				float ahead = z + hash(vec2(float(k), 3.1)) * p.z * 0.5;
				if (ahead > best) {
					best = ahead;
					normal = vec3(off, z) / r;
					above = (el - p.w) / p.z;
				}
			}
		}
		if (best > -1.0) {
			vec3 forward = normalize(vec3(d.x, 0.0, d.z));
			vec3 right = normalize(cross(forward, vec3(0.0, 1.0, 0.0)));
			vec3 light = normalize(vec3(dot(sun_way, right), sun_way.y, -dot(sun_way, forward)));
			float turn = dot(normal, light) + (rag - 0.5) * 0.3;
			// shaded: a puff's turn from the sun, the crescent under it and the band along the heap's base
			bool sunny = turn > 0.05 && normal.y + normal.z * 0.9 > 0.0 && above > 0.28 + 0.3 * rag;
			colour = mix(sunny ? lit : shaded, horizon, (1.0 - smoothstep(0.0, hazed, el)) * 0.5);
		}
	}
	COLOR = colour;
}
