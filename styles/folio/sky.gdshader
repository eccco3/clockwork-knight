// Folio's sky, drawn on the paper: a wash from cream at the horizon to soft blue overhead; flat-bottomed clouds in
// rows, small near the horizon and larger above, each a run of round puffs on a level base, cream above and
// blue-grey beneath with a few strokes of hatching there, inked round their edges and along the tops of the puffs
// inside; and two far ranges of hills inked along their ridges, round trees on the nearer. Everything is drawn by
// the way it lies from the eye, so the picture holds still as the view turns. Below the hills lies the paper, into
// which the ground fades.
shader_type sky;

uniform vec3 paper : source_color = vec3(0.92, 0.90, 0.82);
uniform vec3 low : source_color = vec3(0.82, 0.87, 0.87);
uniform vec3 zenith : source_color = vec3(0.53, 0.66, 0.80);
uniform vec3 cloud : source_color = vec3(0.97, 0.95, 0.89);
uniform vec3 cloud_shade : source_color = vec3(0.76, 0.80, 0.86);
uniform vec3 hills_far : source_color = vec3(0.74, 0.79, 0.82);
uniform vec3 hills_near : source_color = vec3(0.74, 0.78, 0.69);
uniform vec3 ink : source_color = vec3(0.10, 0.11, 0.19);
// The share of the places a cloud may be that hold one, and how heavily the sky's lines are inked.
uniform float cover = 0.5;
uniform float far_ink = 0.6;
uniform float nib = 1.25;

float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float noise(float x, float seed) {
	float i = floor(x);
	float f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(hash(vec2(i, seed)), hash(vec2(i + 1.0, seed)), f);
}

// A ridge's height (radians above the horizon) at bearing `a` (radians).
float ridge(float a, float seed, float base, float tall) {
	float x = a * 3.0;
	return base + tall * (noise(x, seed) * 0.55 + noise(x * 2.3, seed + 7.0) * 0.3 + noise(x * 5.9, seed + 3.0) * 0.15);
}

// A row of clouds at bearing `a` and elevation `e`: x, how far inside the nearest cloud (negative outside), in
// radians; y, how far from the edge of a puff that lies inside the cloud, along its top; z, how high in the
// cloud, 0 at its base and 1 at its top.
vec3 clouds(float a, float e, float row) {
	float cells = 14.0 - row * 4.0;
	float tall = 0.026 + row * 0.03;
	float base = 0.05 + row * row * 0.035 + row * 0.045 + (noise(a * 2.0, row) - 0.5) * 0.01;
	float x = a / TAU * cells;
	float width = TAU / cells;
	float inside = -1.0;
	float inner = 1.0;
	float up = 0.0;
	for (int k = -1; k <= 1; k++) {
		float c = floor(x) + float(k);
		if (hash(vec2(c, row * 7.0 + 1.0)) > cover) {
			continue;
		}
		float crease = 1.0;
		float h = tall * (0.7 + 0.5 * hash(vec2(c, row * 7.0 + 4.0)));
		float span = h * (2.2 + 1.4 * hash(vec2(c, row * 7.0 + 2.0)));
		float middle = (c + 0.5 + (hash(vec2(c, row * 7.0 + 3.0)) - 0.5) * 0.4) * width;
		float puffs_in = -1.0;
		for (int m = 0; m < 4; m++) {
			float s = (float(m) + 0.5) / 4.0;
			float r = h * (0.5 + 0.5 * sin(s * PI)) * (0.8 + 0.35 * hash(vec2(c * 4.0 + float(m), row)));
			vec2 centre = vec2(middle + (s - 0.5) * span + (hash(vec2(c * 4.0 + float(m), row + 9.0)) - 0.5) * span * 0.1,
				base + r * 0.3);
			vec2 off = vec2(a - centre.x, e - centre.y) / vec2(r * 1.25, r);
			float d = (1.0 - length(off)) * r;
			// the top of a puff where it lies over the puffs before it is inked too, as a cloud is drawn
			if (e > centre.y + r * 0.2 && puffs_in > 0.0) {
				crease = min(crease, abs(d));
			}
			puffs_in = max(puffs_in, d);
		}
		float cut = min(puffs_in, e - base);
		if (cut > inside) {
			inside = cut;
			up = clamp((e - base) / (h * 1.2), 0.0, 1.0);
			inner = crease;
		}
	}
	return vec3(inside, inner, up);
}

void sky() {
	vec3 d = normalize(EYEDIR);
	float e = asin(clamp(d.y, -1.0, 1.0));
	float a = atan(d.x, d.z);
	float px = max(fwidth(e), 1e-5);
	float line_w = nib * px;

	vec3 col = mix(mix(paper, low, smoothstep(0.0, 0.16, e)), zenith, smoothstep(0.1, 0.8, e));
	float drawn = 0.0;

	for (int row = 2; row >= 0; row--) {
		vec3 c = clouds(a, e, float(row));
		if (c.x > -line_w) {
			float under = c.z + (noise(a * 60.0, float(row)) - 0.5) * 0.12 - 0.06 * sin(a / (0.012 + 0.012 * float(row)));
			vec3 tone = mix(cloud_shade, cloud, step(0.38, under));
			float rows_of = e / (px * 4.0);
			float hatch = step(fract(rows_of), 0.3) * step(under, 0.3)
				* step(0.35, noise(a / px * 0.08 + floor(rows_of) * 3.7, float(row) + 5.0));
			tone = mix(tone, mix(ink, cloud_shade, 0.5), hatch * 0.6);
			col = c.x > 0.0 ? tone : col;
			float edge = 1.0 - smoothstep(0.0, line_w, abs(c.x));
			float puff = c.x > line_w ? (1.0 - smoothstep(0.0, line_w * 0.8, c.y)) * 0.75 : 0.0;
			drawn = c.x > 0.0 ? max(edge, puff) : max(drawn, edge);
		}
	}

	float far = ridge(a, 1.0, 0.006, 0.03);
	float near = ridge(a + 1.7, 5.0, -0.004, 0.022);
	float cell = floor(a / TAU * 160.0);
	for (int k = -1; k <= 1; k++) {
		float c = cell + float(k);
		if (hash(vec2(c, 2.0)) < 0.42) {
			float centre = (c + 0.5 + (hash(vec2(c, 4.0)) - 0.5) * 0.6) * TAU / 160.0;
			float rad = 0.0035 + 0.004 * hash(vec2(c, 6.0));
			float off = a - centre;
			near = max(near, ridge(centre + 1.7, 5.0, -0.004, 0.022) + rad * 0.8 + sqrt(max(rad * rad - off * off, 0.0)));
		}
	}
	if (e < far + line_w) {
		col = e < far ? mix(hills_far, paper, 0.25) : col;
		drawn = max(drawn, (1.0 - smoothstep(0.0, line_w, abs(e - far))) * 0.7);
	}
	if (e < near + line_w) {
		col = e < near ? hills_near : col;
		drawn = max(drawn, 1.0 - smoothstep(0.0, line_w, abs(e - near)));
	}
	col = mix(col, paper, smoothstep(-0.002, -0.03, e));
	COLOR = mix(col, mix(col, ink, far_ink), drawn);
}
