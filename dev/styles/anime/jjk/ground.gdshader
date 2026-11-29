// The hill as the show's background art paints ground: the realistic scans of earth and moss used as a
// photograph under the paint, their values pushed into three flat tones whose edges follow jjk.gd's brush, the
// scan's darkest crevices drawn over as ink near the eye, coloured as night grass and bare earth. The moon lights
// it in one hard band against the ambient shade, cast shadows fall as hard shapes, a blast's lamp as a flat pool,
// and the haze takes it toward the horizon, red on the far side. Everything lies in the ground's own place, so
// the paint holds under the camera. Also paints the cedars beyond the walls, with `tree` set.
shader_type spatial;
render_mode cull_back, specular_disabled;

uniform sampler2D daub : repeat_enable, filter_linear_mipmap;
uniform sampler2D mud_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mud_height : hint_default_black, filter_linear_mipmap, repeat_enable;
uniform sampler2D moss_height : hint_default_black, filter_linear_mipmap, repeat_enable;
uniform sampler2D moss_map : hint_default_black, filter_linear, repeat_disable;
uniform float map_size = 320.0;
uniform vec2 moss_edge = vec2(0.42, 0.72);
uniform vec3 moon = vec3(0.4, 0.7, 0.6);
uniform vec3 ember = vec3(-0.4, 0.15, -0.9);
uniform vec3 grass_low : source_color = vec3(0.060, 0.150, 0.180);
uniform vec3 grass_mid : source_color = vec3(0.110, 0.250, 0.260);
uniform vec3 grass_high : source_color = vec3(0.200, 0.400, 0.380);
uniform vec3 earth_low : source_color = vec3(0.090, 0.090, 0.170);
uniform vec3 earth_mid : source_color = vec3(0.170, 0.160, 0.250);
uniform vec3 earth_high : source_color = vec3(0.300, 0.280, 0.370);
uniform vec3 ink : source_color = vec3(0.010, 0.012, 0.030);
uniform vec3 mist : source_color = vec3(0.150, 0.290, 0.380);
uniform vec3 mist_red : source_color = vec3(0.440, 0.090, 0.120);
uniform float mists = 0.012;
uniform float inked = 14.0;
uniform bool tree = false;

varying vec3 place;
varying vec3 slope;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	slope = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
}

void fragment() {
	vec2 at = tree ? vec2(place.x + place.z, place.y * 2.4) : place.xz;
	float far = length(VERTEX);
	vec3 paint;
	if (tree) {
		float cell = texture(daub, at * vec2(0.08, 0.25)).r;
		paint = mix(grass_low * 0.45, grass_mid * 0.7, smoothstep(0.55, 0.57, cell + (normalize(slope).y) * 0.3));
	} else {
		float moss = smoothstep(moss_edge.x, moss_edge.y, texture(moss_map, at / map_size + 0.5).r + (texture(daub, at * 0.05).b - 0.5) * 0.3);
		vec2 mu = at / 2.6;
		vec2 su = at / 2.2 + vec2(0.61, 0.29);
		float photo = dot(mix(texture(mud_albedo, mu).rgb, texture(moss_albedo, su).rgb, moss), vec3(0.3, 0.55, 0.15));
		float deep = mix(texture(mud_height, mu).r, texture(moss_height, su).r, moss);
		// level dabs along the contour of the slope, then the photograph's values pushed into three tones
		vec2 stroke = vec2(at.x * 0.62 + at.y * 0.36, at.y * 0.62 - at.x * 0.36) * vec2(0.05, 0.17);
		float dab = texture(daub, stroke).r * 0.5 + texture(daub, stroke * 3.3 + 0.37).r * 0.25 + texture(daub, at * 0.012).b * 0.5;
		float value = photo * 2.2 + dab * 0.55 - 0.55 + (normalize(slope).y - 0.92) * 1.4;
		float edge = fwidth(value) + 0.01;
		float mid = smoothstep(0.30 - edge, 0.30 + edge, value);
		float high = smoothstep(0.62 - edge, 0.62 + edge, value);
		float green = smoothstep(0.4, 0.6, moss);
		vec3 grass = mix(mix(grass_low, grass_mid, mid), grass_high, high);
		vec3 earth = mix(mix(earth_low, earth_mid, mid), earth_high, high);
		paint = mix(earth, grass, green) * (0.94 + 0.12 * texture(daub, at * 0.35).g);
		// the scan's crevices drawn over in ink, near the eye only
		float crack = smoothstep(0.10, 0.04, deep) * (1.0 - smoothstep(inked * 0.5, inked, far));
		paint = mix(paint, ink, crack * 0.85);
	}
	vec3 way = normalize(place - CAMERA_POSITION_WORLD);
	float toward_glow = pow(max(dot(normalize(way.xz + vec2(0.0001)), normalize(ember.xz)), 0.0), 2.0);
	float air = 1.0 - exp(-mists * far);
	ALBEDO = paint * (1.0 - air * 0.95);
	EMISSION = mix(mist, mist_red, toward_glow) * air;
	ROUGHNESS = 1.0;
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		float band = smoothstep(0.45, 0.55, ATTENUATION) * smoothstep(0.0, 0.08, facing);
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * band;
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * smoothstep(0.02, 0.04, ATTENUATION * max(facing, 0.0)) * 0.6;
	}
}
