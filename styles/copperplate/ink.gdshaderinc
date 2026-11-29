// What every surface of the copperplate style writes in place of a colour, for plate.gdshader to print:
//   red          the light that falls on it, 0 dark to 1 lit, times how pale its own colour is; from 4 (none) to 5
//                (full) it is instead a wash of the elixir's green, cut with lines of one weight
//   green, blue  how near each point lies to an engraved line, in two sets that cross: 0 on a line, 1 midway
//                between two, more where no line may be cut
// The plate inks a line as far out as the dark there asks, so lines swell in shade and thin away in light, under
// any number of lamps.

// How near `at` lies to the nearest of the lines ruled at its whole numbers, kept from half of `pixels` to
// `pixels` apart on screen whatever the distance: as they would crowd, every other line thins away and the rest
// swell to keep the tone; as they would gape, new ones swell in between.
float ruled(float at, float pixels) {
	float lod = log2(max(fwidth(at), 0.0000001) * pixels);
	float fade = fract(lod);
	float x = at / exp2(floor(lod)) * 0.5;
	float even = abs(x - round(x)) * 2.0;
	return min(min(2.0 * even / (1.0 + fade), 2.0 * (1.0 - even) / max(1.0 - fade, 0.001)), 4.0);
}

// The light one lamp sheds, for light() to add to DIFFUSE_LIGHT's red: it wraps a little way round a form, so
// that the lines swell gradually toward its shaded side.
float shed(vec3 normal, vec3 light, float attenuation, vec3 colour) {
	return clamp((dot(normal, light) + 0.3) / 1.3, 0.0, 1.0) * attenuation * dot(colour, vec3(0.3, 0.6, 0.1)) / 3.14159265;
}

// The light of the whole sky on a surface whose normal is `normal` in view space, for EMISSION's red (times the
// surface's own tone): it keeps form in the shade, where what faces down goes darkest.
float sky_light(vec3 normal, mat4 inv_view) {
	return 0.34 * (0.5 + 0.5 * (inv_view * vec4(normal, 0.0)).y);
}
