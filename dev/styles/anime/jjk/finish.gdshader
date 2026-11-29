// The finish over the whole picture, as the show's compositing has it: the colours split toward the edges of the
// lens, a grade that sinks the darks into indigo and lifts the reds, and a heavy vignette. While `impact` is set
// the frame is an impact frame: the picture cut to two values, white and black, swapped on alternate frames by
// `flip`, with crimson bleeding along every border between them, streaks flung out from `focus` and black
// lightning edged in crimson cracking out from it.
shader_type canvas_item;

uniform sampler2D screen : hint_screen_texture, filter_linear_mipmap;
uniform float split = 0.0016;
uniform vec3 lift : source_color = vec3(0.010, 0.008, 0.035);
uniform float contrast = 1.06;
uniform float saturation = 1.08;
uniform vec4 vignette : source_color = vec4(0.008, 0.006, 0.025, 0.62);
uniform float impact = 0.0;
uniform float flip = 0.0;
uniform vec2 focus = vec2(0.5, 0.5);
uniform float seed = 0.0;
uniform float cut = 0.32;
uniform vec3 crimson : source_color = vec3(0.78, 0.02, 0.06);

float value(vec2 uv) {
	return dot(textureLod(screen, uv, 0.0).rgb, vec3(0.3, 0.55, 0.15));
}

void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 from = uv - 0.5;
	float reach = dot(from, from);
	vec3 c;
	c.r = textureLod(screen, uv - from * split * reach * 4.0, 0.0).r;
	c.g = textureLod(screen, uv, 0.0).g;
	c.b = textureLod(screen, uv + from * split * reach * 4.0, 0.0).b;
	float grey = dot(c, vec3(0.3, 0.55, 0.15));
	c = mix(vec3(grey), c, saturation);
	c = (c - 0.5) * contrast + 0.5;
	c = max(c, 0.0) + lift * (1.0 - clamp(grey * 3.0, 0.0, 1.0));
	float corner = smoothstep(0.18, 0.75, reach * 1.6);
	c = mix(c, vignette.rgb, corner * vignette.a);
	if (impact > 0.5) {
		vec2 px = SCREEN_PIXEL_SIZE * 2.5;
		float here = step(cut, value(uv));
		float near = step(cut, value(uv + vec2(px.x, 0.0))) + step(cut, value(uv - vec2(px.x, 0.0)))
			+ step(cut, value(uv + vec2(0.0, px.y))) + step(cut, value(uv - vec2(0.0, px.y)));
		float border = step(0.5, abs(near - here * 4.0));
		vec2 out_ = uv - focus;
		out_.x *= SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x;
		float round_ = atan(out_.y, out_.x);
		float streak = fract(sin(floor(round_ * 38.0 + seed * 7.0) * 91.7 + seed) * 4375.85);
		float flung = step(0.8, streak) * smoothstep(0.16 + streak * 0.2, 0.36 + streak * 0.3, length(out_));
		float white = abs(here - flip);
		white = mix(white, 1.0 - flip, flung);
		c = mix(vec3(white), crimson, border * (1.0 - flung));
		c = mix(c, crimson * 0.9, (1.0 - white) * smoothstep(0.55, 0.2, length(out_)) * 0.25 * flip);
		float bolt = 0.0;
		float scorch = 0.0;
		for (int k = 0; k < 6; k++) {
			float fk = float(k);
			float a = (fk + fract(sin(fk * 17.3 + seed) * 921.1) * 0.8) * 1.0472;
			vec2 way = vec2(cos(a), sin(a));
			float along = dot(out_, way);
			float reach = 0.3 + 0.45 * fract(sin(fk * 5.1 + seed * 1.3) * 311.7);
			float step_ = floor(along * 20.0);
			float wander = mix(fract(sin((step_ + fk * 31.0) * 12.989 + seed) * 43758.5),
				fract(sin((step_ + 1.0 + fk * 31.0) * 12.989 + seed) * 43758.5), fract(along * 20.0)) - 0.5;
			float off = abs(dot(out_, vec2(-way.y, way.x)) - wander * 0.06 * smoothstep(0.0, 0.08, along));
			float wide = 0.007 * (1.0 - along / reach) + 0.0015;
			float on = step(0.015, along) * step(along, reach);
			bolt = max(bolt, on * step(off, wide));
			scorch = max(scorch, on * step(off, wide * 2.4 + 0.002));
		}
		c = mix(c, crimson, scorch * (1.0 - bolt));
		c = mix(c, vec3(0.0), bolt);
	}
	COLOR = vec4(c, 1.0);
}
