// Crystal dawn's one material: a mesh's point colours on facets shaded flat, whatever its normals say, so that
// skinned and bent meshes stay cut planes. `tint` varies one figure from the next, and `glow` lights the colour
// from within.
shader_type spatial;
render_mode specular_disabled;

instance uniform vec3 tint : source_color = vec3(1.0);
uniform float glow = 0.0;
// How far past the terminator the low sun still warms a facet, and how soon it is fully lit.
uniform float wrap = 0.2;
uniform float full = 0.7;

void fragment() {
	NORMAL = normalize(cross(dFdy(VERTEX), dFdx(VERTEX)));
	ALBEDO = COLOR.rgb * tint;
	EMISSION = ALBEDO * glow;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	DIFFUSE_LIGHT += smoothstep(-wrap, full, dot(NORMAL, LIGHT)) * ATTENUATION * LIGHT_COLOR / PI;
}
