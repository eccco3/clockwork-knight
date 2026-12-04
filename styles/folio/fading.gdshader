// Folio's figures and things as they fade from sight, as a felled tree does as it falls: painted as
// styles/folio/figure.gdshaderinc says, see-through by their `fade`, and inked round by their next pass,
// styles/folio/rim.gdshader, for the lens sees nothing see-through. Each writes its depth, so that only its nearest
// face shows, and is drawn after the lens, so that the lines of what stands behind it fade behind it too.
shader_type spatial;
render_mode ambient_light_disabled, depth_draw_always;

#define FADING
#include "res://styles/folio/figure.gdshaderinc"
