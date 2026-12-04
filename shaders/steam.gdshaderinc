// A stretch of the black steam a needle trails (scripts/steam.gd): a strip from where the needle's end was a step
// ago to where it is, turned about its length to face the eye, that lives out its whole life here, so that the
// script writes it once and never touches it again. Its instance says everything about it:
//   its origin          its head, where the needle's end is
//   its basis' x        the way back to its tail, where the needle's end was
//   its basis' y        its width where it is laid and as it thins away, in metres, in x and y
//   its custom data     the second its head was laid, the seconds its tail was laid before that, the seconds each
//                       bit of it lingers, and a number of its own
// Each bit of it lives from its laying until it has lingered, swelling as it goes. A shader including this draws
// the strip in fragment(), discarding what lies outside the steam: steam_swell() is its half width there, and
// `out_` how far across the strip a point lies.

uniform float now = 0.0;

// How far through its life the steam here is, 0 as it is laid and 1 as it is gone.
varying float life;
// Metres across the strip from its middle.
varying float out_;
// Where in the world it is, for the steam's wisps to hold their places as it thins, and the way the needle flew.
varying vec3 world;
varying flat vec3 way;
varying flat vec2 wide;
varying flat float own;

float steam_hash(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

// Smooth noise from 0 to 1 through the world.
float steam_noise(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(steam_hash(i), steam_hash(i + vec3(1, 0, 0)), f.x), mix(steam_hash(i + vec3(0, 1, 0)), steam_hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(steam_hash(i + vec3(0, 0, 1)), steam_hash(i + vec3(1, 0, 1)), f.x), mix(steam_hash(i + vec3(0, 1, 1)), steam_hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

// The steam's half width where it has swollen to, in metres.
float steam_swell() {
	return 0.5 * mix(wide.x, wide.y, sqrt(clamp(life, 0.0, 1.0)));
}

void vertex() {
	vec3 head = MODEL_MATRIX[3].xyz;
	vec3 back = MODEL_MATRIX[0].xyz;
	wide = MODEL_MATRIX[1].xy;
	own = INSTANCE_CUSTOM.w;
	way = length(back) > 0.0 ? -normalize(back) : vec3(0.0, 0.0, 1.0);
	// 0 at the tail, 1 at the head
	float along = VERTEX.y + 0.5;
	life = (now - INSTANCE_CUSTOM.x + INSTANCE_CUSTOM.y * (1.0 - along)) / INSTANCE_CUSTOM.z;
	bool gone = now - INSTANCE_CUSTOM.x >= INSTANCE_CUSTOM.z;
	out_ = gone ? 0.0 : VERTEX.x * max(wide.x, wide.y);
	world = head + back * (1.0 - along);
	vec3 seen = (VIEW_MATRIX * vec4(world, 1.0)).xyz;
	vec3 aside = cross((VIEW_MATRIX * vec4(back, 0.0)).xyz, seen);
	aside = length(aside) > 1e-9 ? normalize(aside) : vec3(1.0, 0.0, 0.0);
	VERTEX = seen + aside * out_;
	world += (INV_VIEW_MATRIX * vec4(aside * out_, 0.0)).xyz;
	NORMAL = vec3(0.0, 0.0, 1.0);
}
