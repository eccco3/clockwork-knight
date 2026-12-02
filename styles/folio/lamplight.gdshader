// The hall's lamps as Folio's painter places them: where each stands and how far it throws, with nothing in its
// way. styles/folio/hall.gd draws this once over a sheet of level slices of the hall, `across` to a row, each
// `slice` cells of `cell` metres from `from`. A cell holds the light arriving there, each lamp's falling off as the
// renderer's lights do: in alpha the whole of it, and in the colour half of that plus half of its net flow along
// x, y and z, which room.gdshader turns to face a surface.
shader_type canvas_item;
render_mode blend_disabled, unshaded;

const int MOST = 48;

uniform int count = 0;
// Each lamp: where it stands and how bright, then its range and how it thins with distance.
uniform vec4 lamps[MOST];
uniform vec2 falls[MOST];
uniform vec3 from;
uniform vec3 cell = vec3(1.0);
uniform vec2 slice = vec2(1.0);
uniform float across = 1.0;
// A lamp is no brighter nearer than this, in metres: the cells cannot hold its spike.
uniform float near = 0.3;

void fragment() {
	vec2 tile = floor(FRAGCOORD.xy / slice);
	vec3 p = from + vec3(FRAGCOORD.x - tile.x * slice.x, tile.y * across + tile.x + 0.5, FRAGCOORD.y - tile.y * slice.y) * cell;
	vec4 sum = vec4(0.0);
	for (int i = 0; i < count; i++) {
		vec3 to = lamps[i].xyz - p;
		float far = length(to);
		float d = max(far, near);
		float spent = d / falls[i].x;
		spent *= spent;
		spent = max(1.0 - spent * spent, 0.0);
		sum += vec4(to / max(far, 1e-4), 1.0) * lamps[i].w * spent * spent * pow(d, -falls[i].y);
	}
	COLOR = vec4(sum.rgb * 0.5 + sum.a * 0.5, sum.a);
}
