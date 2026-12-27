layout(location = 0) out vec4 sceneColor;
layout(location = 1) out vec4 colortex7Out;

layout(location = 2) out vec4 skinAlbedo;
layout(location = 3) out vec4 skinNormal;
in vec3 flatNormal;

/* DRAWBUFFERS:4763 */

#include "/lib/Head/Common.inc"
#include "/lib/Head/Uniforms.inc"
#include "/lib/Head/Functions.inc"

uniform sampler2D tex;
uniform vec4 entityColor;

in vec4 tint;
in vec2 texcoord;
in vec2 lightmap;
flat in int materialIDs;
flat in int playerEntity;

void main() {
	if (outsideRender(gl_FragCoord.xy)) discard;

    vec4 texel = texture(tex, texcoord, textureBias);
    vec4 albedo = texel * tint;

    #ifdef ENTITY_STATUS_COLOR
        albedo.rgb = mix(albedo.rgb, entityColor.rgb, entityColor.a);
    #endif

    if (playerEntity == 1) {
        if (texel.a < 0.1) discard;
        albedo.a = 1.0;
    } else if (albedo.a < 0.01) discard;

    if (materialIDs == 12) albedo.rgb = vec3(0.6, 0.5, 1.0);
    #ifdef WHITE_WORLD
        albedo.rgb = vec3(1.0);
    #endif

    // Horizon draws skins before deferred lighting. Only player pixels
    // replace the underlying albedo, normal and parallax shadow.
    skinAlbedo = vec4(0.0);
    skinNormal = vec4(0.0);
    if (playerEntity == 1) {
        skinAlbedo = vec4(albedo.rgb, 1.0);
        skinNormal = vec4(EncodeNormal(normalize(flatNormal)), 0.0, 1.0);
        colortex7Out = vec4(lightmap, (float(materialIDs) + 0.1) / 255.0, 0.0);
        sceneColor = vec4(0.0);
        return;
    }

    float light;
    if (materialIDs == 35) {
        light = 1.0;
    } else if (playerEntity == 1) {
        float blockLight = cube(saturate(lightmap.x));
        float dayFactor = saturate(timeNoon + (timeSunrise + timeSunset) * 0.25);
        float skyFactor = mix(NIGHT_BRIGHTNESS, 1.0, dayFactor);
        float skyLight = cube(saturate(lightmap.y)) * skyFactor;
        light = max(max(blockLight, skyLight), BASIC_BRIGHTNESS + nightVision * 0.1);
    } else {
        float dayFactor = saturate(timeNoon + (timeSunrise + timeSunset) * 0.25);
        float skyFactor = mix(NIGHT_BRIGHTNESS, 1.0, dayFactor);
        light = max(max(saturate(lightmap.x), saturate(lightmap.y) * skyFactor), 0.02);
    }
    sceneColor = vec4(SRGBtoLinear(albedo.rgb) * light, albedo.a);

    colortex7Out = vec4(lightmap, 254.1 / 255.0, 1.0);
}
