// The haze every surface of the take is painted into with distance, in place of the scene's fog: none near, then
// toward `haze` up to `hazes.z` of the way between hazes.x and hazes.y metres, and all of it from fades.x to
// fades.y, where the ground ends. It matches the sky's horizon.
uniform vec3 haze : source_color = vec3(0.8, 0.83, 0.84);
uniform vec3 hazes = vec3(22.0, 150.0, 0.55);
uniform vec2 fades = vec2(118.0, 148.0);

float hazed(float far) {
	return max(smoothstep(hazes.x, hazes.y, far) * hazes.z, smoothstep(fades.x, fades.y, far));
}
