"""Builds Alterant's hand-drawn pencil post-process look (target: Resources/Art_Style_Concept.jpg).

Creates, if missing:
  /Game/Art/PostProcess/HandDrawn/T_PencilHatch            tileable pencil hatch from Resources/pencil_shade.jpg (linear grayscale)
  /Game/Art/PostProcess/HandDrawn/M_PP_HandDrawn           post-process master: tonal hatching, ink lines, paper mottle
  /Game/Art/PostProcess/HandDrawn/MI_PP_HandDrawn_Default  instance with no overrides; duplicate it to tune a level or mood

How the look is built (follows Resources/pencil_shade_notes.md):
  - Lighting is isolated as SceneColor / BaseColor, then desaturated. Hatching only enters where that lighting falls
    below three tone thresholds, so lit skin and lit surfaces keep their painted color.
  - The hatch texture is projected triplanar in world space, using the depth-reconstructed position and the GBuffer
    normal, so strokes stay on surfaces as the camera moves. The one texture supplies three density tiers (a tonal art
    map): the strokes as drawn (light), a 90-degree rotation (cross-hatching), and a mirrored pass at twice the
    frequency (heavy). Rotations by 90 degrees and integer frequency multiples keep the tile seamless.
  - Ink lines come from the second derivative of depth (silhouettes, without firing on flat ground at grazing angles)
    and from normal differences (creases). A low-frequency noise skews and scales the taps, so line weight and position
    drift like a pen stroke.
  - Paper mottle is in screen space, so it stays still like the sheet under the drawing.

The material runs at Scene Color After DOF: linear, pre-exposed color at render resolution, before TSR. TSR therefore
anti-aliases the strokes and lines, and absolute colors (ink, graphite) read close to display values.

Run with absolute project and script paths; the config override skips Python dependency installation:
  UnrealEditor-Cmd.exe "<absolute project path>/Alterant.uproject" -run=pythonscript -script="<absolute project path>/Tools/Python/build_hand_drawn_post_process.py" -unattended -nullrhi -ini:Engine:[/Script/PythonScriptPlugin.PythonScriptPluginSettings]:bRunPipInstallOnStartup=False
-nullrhi compiles no shaders, so that run cannot verify the material. To compile it for D3D and fail on shader errors,
replace -nullrhi with -AllowCommandletRendering, or run the script from the editor with Tools > Execute Python Script.
Writes a report to the path in ALTERANT_HANDDRAWN_REPORT when set. Idempotent: existing assets are left untouched (they
are recompiled to verify, not saved); anything half-built in a failed run is removed.
"""
import os
import traceback

import unreal

FOLDER = "/Game/Art/PostProcess/HandDrawn"
TEXTURE = FOLDER + "/T_PencilHatch"
MASTER = FOLDER + "/M_PP_HandDrawn"
INSTANCE = FOLDER + "/MI_PP_HandDrawn_Default"
NOISE = "/Engine/EngineMaterials/T_Default_MacroVariation"
SOURCE_IMAGE = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Resources", "pencil_shade.jpg")

tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
report = []
failures = []
created = []

unreal.AssetRegistryHelpers.get_asset_registry().search_all_assets(True)

# Returns (light, cross, heavy) pencil coverage, where 1 is bare paper.
# TileUV is frac(world position / tile size), which keeps precision far from the origin. Its wrap would break mip
# selection, so the gradients come from the camera-relative position instead: same derivatives, no wrap, no seams.
HATCH_HLSL = r"""
float3 w = pow(abs(Normal) + 1e-4, BlendSharpness);
w /= dot(w, 1.0);
w *= step(0.02, w);
w /= max(dot(w, 1.0), 1e-4);
float3 gx = ddx(CameraRelativePosition) * InvTileSize;
float3 gy = ddy(CameraRelativePosition) * InvTileSize;
float3 tiers = 0.0;
[unroll]
for (int axis = 0; axis < 3; axis++)
{
    if (w[axis] <= 0.0)
    {
        continue;
    }
    float2 uv = axis == 0 ? TileUV.yz : (axis == 1 ? TileUV.xz : TileUV.xy);
    float2 dx = axis == 0 ? gx.yz : (axis == 1 ? gx.xz : gx.xy);
    float2 dy = axis == 0 ? gy.yz : (axis == 1 ? gy.xz : gy.xy);
    float light = Texture2DSampleGrad(HatchTex, HatchTexSampler, uv, dx, dy).r;
    float crossed = Texture2DSampleGrad(HatchTex, HatchTexSampler, float2(uv.y, -uv.x) + 0.31, float2(dx.y, -dx.x), float2(dy.y, -dy.x)).r;
    float heavy = Texture2DSampleGrad(HatchTex, HatchTexSampler, float2(-uv.x, uv.y) * 2.0 + 0.57, float2(-dx.x, dx.y) * 2.0, float2(-dy.x, dy.y) * 2.0).r;
    tiers += w[axis] * float3(light, crossed, heavy);
}
return tiers;
"""

# Returns (ink coverage 0..1, paper multiplier around 1), both in screen space.
# Silhouettes use the depth second derivative across both diagonals, relative to depth, so planes at grazing angles stay
# clean. Creases use the largest normal difference. Noise skews and scales the tap pattern for a hand-drawn line, and
# BoilFPS above 0 re-rolls it a few times a second (line boil). The noise texture is sRGB, so samples are returned to
# gamma space to centre them near 0.5. Line width scales with render height, so 1080p and 4K draw the same weight.
SKETCH_HLSL = r"""
float2 screen = Parameters.SvPosition.xy * View.ViewSizeAndInvSize.w;
float2 seed = frac(floor(SceneTime * BoilFPS) * float2(0.3713, 0.7187));
float n1 = pow(Texture2DSampleLevel(NoiseTex, NoiseTexSampler, screen * 2.3 + seed, 0).r, 0.4545);
float n2 = pow(Texture2DSampleLevel(NoiseTex, NoiseTexSampler, screen * 2.3 + seed + float2(0.47, 0.13), 0).r, 0.4545);
float n3 = pow(Texture2DSampleLevel(NoiseTex, NoiseTexSampler, screen * 9.7 + seed.yx, 0).r, 0.4545);
float radius = Thickness * View.ViewSizeAndInvSize.y / 1080.0 * max(0.35, 1.0 + (n1 - 0.5) * 2.0 * Wobble);
float2 shift = (float2(n1, n2) - 0.5) * 2.0 * Wobble * radius;

float dC = SceneTextureFetch(PPI_SceneDepth, shift).r;
float d0 = SceneTextureFetch(PPI_SceneDepth, shift + float2(-radius, -radius)).r;
float d1 = SceneTextureFetch(PPI_SceneDepth, shift + float2( radius, -radius)).r;
float d2 = SceneTextureFetch(PPI_SceneDepth, shift + float2(-radius,  radius)).r;
float d3 = SceneTextureFetch(PPI_SceneDepth, shift + float2( radius,  radius)).r;
float silhouette = (abs(d0 + d3 - 2.0 * dC) + abs(d1 + d2 - 2.0 * dC)) / max(dC, 1.0);

float3 nC = SceneTextureFetch(PPI_WorldNormal, shift).rgb;
float3 m0 = SceneTextureFetch(PPI_WorldNormal, shift + float2(-radius, -radius)).rgb;
float3 m1 = SceneTextureFetch(PPI_WorldNormal, shift + float2( radius, -radius)).rgb;
float3 m2 = SceneTextureFetch(PPI_WorldNormal, shift + float2(-radius,  radius)).rgb;
float3 m3 = SceneTextureFetch(PPI_WorldNormal, shift + float2( radius,  radius)).rgb;
float crease = 1.0 - min(min(dot(m0, nC), dot(m1, nC)), min(dot(m2, nC), dot(m3, nC)));

float ink = max(saturate((silhouette - DepthThreshold) * Gain), saturate((crease - NormalThreshold) * Gain));
ink *= lerp(1.0, saturate((n3 - 0.2) / 0.6), Breakup);

float grain = pow(Texture2DSampleLevel(NoiseTex, NoiseTexSampler, screen * PaperScale, 0).r, 0.4545);
float paper = 1.0 + (grain - 0.5) * 2.0 * PaperStrength;
return float2(ink, paper);
"""


def exists(path):
    return eal.does_asset_exist(path)


def link(source, target, target_input, source_output=""):
    if not mel.connect_material_expressions(source, source_output, target, target_input):
        failures.append("link failed: %s[%s] -> %s.%s" % (source.get_name(), source_output, target.get_name(), target_input))


class Graph:
    """Small helpers that place nodes on a material and wire them by input name."""

    def __init__(self, material):
        self.material = material

    def make(self, expression_class, x=0, y=0):
        return mel.create_material_expression(self.material, expression_class, x, y)

    def scalar(self, name, value, group, priority, desc=""):
        node = self.make(unreal.MaterialExpressionScalarParameter)
        node.set_editor_property("parameter_name", name)
        node.set_editor_property("default_value", value)
        node.set_editor_property("group", group)
        node.set_editor_property("sort_priority", priority)
        node.set_editor_property("desc", desc)
        return node

    def vector(self, name, rgba, group, priority, desc=""):
        node = self.make(unreal.MaterialExpressionVectorParameter)
        node.set_editor_property("parameter_name", name)
        node.set_editor_property("default_value", unreal.LinearColor(*rgba))
        node.set_editor_property("group", group)
        node.set_editor_property("sort_priority", priority)
        node.set_editor_property("desc", desc)
        return node

    def texture_object(self, name, texture, group, priority, desc=""):
        node = self.make(unreal.MaterialExpressionTextureObjectParameter)
        node.set_editor_property("parameter_name", name)
        node.set_editor_property("texture", texture)
        node.set_editor_property("sampler_type", sampler_for(texture))
        node.set_editor_property("group", group)
        node.set_editor_property("sort_priority", priority)
        node.set_editor_property("desc", desc)
        return node

    def scene_texture(self, scene_texture_id):
        node = self.make(unreal.MaterialExpressionSceneTexture)
        node.set_editor_property("scene_texture_id", scene_texture_id)
        return node

    def mask(self, source, channels, source_output=""):
        node = self.make(unreal.MaterialExpressionComponentMask)
        for channel in "rgba":
            node.set_editor_property(channel, channel in channels)
        link(source, node, "", source_output)
        return node

    def unary(self, expression_class, source, source_output=""):
        node = self.make(expression_class)
        link(source, node, "", source_output)
        return node

    def binary(self, expression_class, a, b):
        node = self.make(expression_class)
        link(a, node, "A")
        link(b, node, "B")
        return node

    def lerp(self, a, b, alpha, const_a=None, const_b=None):
        node = self.make(unreal.MaterialExpressionLinearInterpolate)
        if a is None:
            node.set_editor_property("const_a", const_a)
        else:
            link(a, node, "A")
        if b is None:
            node.set_editor_property("const_b", const_b)
        else:
            link(b, node, "B")
        link(alpha, node, "Alpha")
        return node

    def reciprocal(self, source):
        node = self.make(unreal.MaterialExpressionDivide)
        node.set_editor_property("const_a", 1.0)
        link(source, node, "B")
        return node

    def depth_fade(self, depth, start, end):
        """1 nearer than start, 0 beyond end, linear between."""
        span = self.binary(unreal.MaterialExpressionSubtract, end, start)
        offset = self.binary(unreal.MaterialExpressionSubtract, depth, start)
        ramp = self.unary(unreal.MaterialExpressionSaturate, self.binary(unreal.MaterialExpressionDivide, offset, span))
        return self.unary(unreal.MaterialExpressionOneMinus, ramp)

    def custom(self, description, code, output_type, input_names):
        node = self.make(unreal.MaterialExpressionCustom)
        node.set_editor_property("description", description)
        node.set_editor_property("code", code.strip())
        node.set_editor_property("output_type", output_type)
        inputs = []
        for input_name in input_names:
            custom_input = unreal.CustomInput()
            custom_input.set_editor_property("input_name", input_name)
            inputs.append(custom_input)
        node.set_editor_property("inputs", inputs)
        return node


def sampler_for(texture):
    """The sampler type a texture's own settings require; a mismatch is a material compile error."""
    compression = texture.get_editor_property("compression_settings")
    srgb = texture.get_editor_property("srgb")
    types = unreal.MaterialSamplerType
    if compression == unreal.TextureCompressionSettings.TC_GRAYSCALE:
        return types.SAMPLERTYPE_GRAYSCALE if srgb else types.SAMPLERTYPE_LINEAR_GRAYSCALE
    if compression == unreal.TextureCompressionSettings.TC_MASKS:
        return types.SAMPLERTYPE_MASKS
    return types.SAMPLERTYPE_COLOR if srgb else types.SAMPLERTYPE_LINEAR_COLOR


def build_texture():
    """Linear grayscale, per pencil_shade_notes.md, so stroke values reach the shader unchanged."""
    if exists(TEXTURE):
        report.append("kept existing " + TEXTURE)
        return
    if not os.path.isfile(SOURCE_IMAGE):
        raise RuntimeError("missing source image " + SOURCE_IMAGE)
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", SOURCE_IMAGE)
    task.set_editor_property("destination_path", FOLDER)
    task.set_editor_property("destination_name", "T_PencilHatch")
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", False)
    task.set_editor_property("save", False)
    tools.import_asset_tasks([task])
    created.append(TEXTURE)
    texture = unreal.load_asset(TEXTURE)
    if texture is None:
        raise RuntimeError("import produced no texture at " + TEXTURE)
    texture.set_editor_property("srgb", False)
    texture.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_GRAYSCALE)
    eal.save_loaded_asset(texture)


def build_master():
    if exists(MASTER):
        report.append("kept existing " + MASTER)
        return
    hatch_texture = unreal.load_asset(TEXTURE)
    noise_texture = unreal.load_asset(NOISE)
    if hatch_texture is None or noise_texture is None:
        raise RuntimeError("missing texture: %s=%s, %s=%s" % (TEXTURE, hatch_texture, NOISE, noise_texture))

    material = tools.create_asset("M_PP_HandDrawn", FOLDER, unreal.Material, unreal.MaterialFactoryNew())
    created.append(MASTER)
    material.set_editor_property("material_domain", unreal.MaterialDomain.MD_POST_PROCESS)
    material.set_editor_property("blendable_location", unreal.BlendableLocation.BL_SCENE_COLOR_AFTER_DOF)
    g = Graph(material)

    # Parameters. Defaults are tuned toward Art_Style_Concept.jpg as starting points, not measured values.
    lighting, hatching, ink, paper, output = "1 Lighting", "2 Hatching", "3 Ink", "4 Paper", "5 Output"
    albedo_floor = g.scalar("AlbedoFloor", 0.04, lighting, 0, "Smallest BaseColor divided by, so dark or missing albedo cannot blow up the lighting estimate.")
    lighting_reference = g.scalar("LightingReference", 1.0, lighting, 1, "Lighting level treated as fully lit. Raise it to hatch more of a brightly exposed scene.")
    tone_thresholds = g.vector("ToneThresholds", (0.6, 0.32, 0.14, 0.0), lighting, 2, "Lighting levels where the light (R), cross (G) and heavy (B) hatching tiers begin.")
    tone_softness = g.scalar("ToneSoftness", 0.12, lighting, 3, "How gradually each tier fades in below its threshold.")

    hatch_param = g.texture_object("HatchTexture", hatch_texture, hatching, 0, "Tileable pencil strokes, linear grayscale; 1 is bare paper.")
    tile_size = g.scalar("HatchTileSize", 120.0, hatching, 1, "World size in cm covered by one repeat of the hatch texture.")
    blend_sharpness = g.scalar("HatchBlendSharpness", 6.0, hatching, 2, "Triplanar blend falloff. Higher values give narrower seams between projections.")
    ink_level = g.scalar("HatchInkLevel", 0.3, hatching, 3, "Texture value read as full graphite.")
    paper_level = g.scalar("HatchPaperLevel", 0.88, hatching, 4, "Texture value read as bare paper; lighter values are clamped to it.")
    tier_strength = g.vector("TierStrength", (0.6, 0.75, 0.9, 0.0), hatching, 5, "Opacity of the light (R), cross (G) and heavy (B) tiers.")
    graphite_color = g.vector("GraphiteColor", (0.07, 0.065, 0.06, 1.0), hatching, 6, "Color the scene is multiplied toward under a full stroke.")
    shadow_desaturation = g.scalar("ShadowDesaturation", 0.35, hatching, 7, "Desaturation applied with the light tier, for the muted shadows of a pencil drawing.")
    hatch_fade_start = g.scalar("HatchFadeStart", 6000.0, hatching, 8, "Depth in cm where hatching starts to fade.")
    hatch_fade_end = g.scalar("HatchFadeEnd", 30000.0, hatching, 9, "Depth in cm beyond which there is no hatching, including the sky.")

    ink_color = g.vector("InkColor", (0.012, 0.010, 0.009, 1.0), ink, 0, "Line color, in linear pre-exposed units.")
    ink_opacity = g.scalar("InkOpacity", 0.85, ink, 1)
    ink_thickness = g.scalar("InkThickness", 1.0, ink, 2, "Line radius in pixels at 1080p; scaled with resolution.")
    ink_wobble = g.scalar("InkWobble", 0.5, ink, 3, "How much line weight and position drift along a stroke.")
    ink_breakup = g.scalar("InkBreakup", 0.35, ink, 4, "Gaps and pressure changes along lines.")
    boil_fps = g.scalar("InkBoilFPS", 0.0, ink, 5, "Times per second the line wobble re-rolls. 0 keeps lines still; 4 to 8 gives a hand-animated boil.")
    depth_threshold = g.scalar("InkDepthThreshold", 0.02, ink, 6, "Relative depth change that starts a silhouette line.")
    normal_threshold = g.scalar("InkNormalThreshold", 0.3, ink, 7, "Normal difference (1 - cosine) that starts a crease line.")
    ink_gain = g.scalar("InkGain", 6.0, ink, 8, "How quickly lines reach full strength past their thresholds.")
    ink_fade_start = g.scalar("InkFadeStart", 2500.0, ink, 9, "Depth in cm where lines start to fade.")
    ink_fade_end = g.scalar("InkFadeEnd", 12000.0, ink, 10, "Depth in cm beyond which there are no lines.")

    noise_param = g.texture_object("NoiseTexture", noise_texture, paper, 0, "Low-frequency noise for paper mottle and line wobble. Expected sRGB, centred near 0.5 in gamma space.")
    paper_scale = g.scalar("PaperScale", 1.5, paper, 1, "Mottle repeats per screen height.")
    paper_strength = g.scalar("PaperStrength", 0.06, paper, 2, "Brightness variation of the paper.")

    saturation = g.scalar("Saturation", 0.85, output, 0, "Overall color saturation of the drawing.")
    effect_amount = g.scalar("EffectAmount", 1.0, output, 1, "0 shows the original image, 1 the full drawing.")
    debug_view = g.scalar("DebugView", 0.0, output, 2, "1 shows the tone tiers as RGB (light, cross, heavy) with lines in black, for tuning thresholds.")

    # Scene inputs.
    scene_color = g.mask(g.scene_texture(unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0), "rgb", "Color")
    base_color = g.mask(g.scene_texture(unreal.SceneTextureId.PPI_BASE_COLOR), "rgb", "Color")
    world_normal = g.mask(g.scene_texture(unreal.SceneTextureId.PPI_WORLD_NORMAL), "rgb", "Color")
    scene_depth = g.mask(g.scene_texture(unreal.SceneTextureId.PPI_SCENE_DEPTH), "r", "Color")

    # Lighting: SceneColor / BaseColor, desaturated (pencil_shade_notes.md), then the three tone tiers.
    ratio = g.binary(unreal.MaterialExpressionDivide, scene_color, g.binary(unreal.MaterialExpressionMax, base_color, albedo_floor))
    lighting_level = g.binary(unreal.MaterialExpressionDivide, g.mask(g.unary(unreal.MaterialExpressionDesaturation, ratio), "r"), lighting_reference)
    below = g.binary(unreal.MaterialExpressionSubtract, tone_thresholds, lighting_level)
    tiers_mask = g.unary(unreal.MaterialExpressionSaturate, g.binary(unreal.MaterialExpressionDivide, below, tone_softness))

    # World-space triplanar hatching.
    absolute_position = g.make(unreal.MaterialExpressionWorldPosition)
    camera_relative_position = g.make(unreal.MaterialExpressionWorldPosition)
    camera_relative_position.set_editor_property("world_position_shader_offset", unreal.WorldPositionIncludedOffsets.WPT_CAMERA_RELATIVE)
    tile_uv = g.unary(unreal.MaterialExpressionFrac, g.binary(unreal.MaterialExpressionDivide, absolute_position, tile_size))
    hatch = g.custom("PencilHatchTriplanar", HATCH_HLSL, unreal.CustomMaterialOutputType.CMOT_FLOAT3,
                     ["HatchTex", "TileUV", "CameraRelativePosition", "Normal", "InvTileSize", "BlendSharpness"])
    link(hatch_param, hatch, "HatchTex")
    link(tile_uv, hatch, "TileUV")
    link(camera_relative_position, hatch, "CameraRelativePosition")
    link(world_normal, hatch, "Normal")
    link(g.reciprocal(tile_size), hatch, "InvTileSize")
    link(blend_sharpness, hatch, "BlendSharpness")

    stroke_range = g.binary(unreal.MaterialExpressionSubtract, paper_level, ink_level)
    strokes = g.unary(unreal.MaterialExpressionSaturate, g.binary(unreal.MaterialExpressionDivide, g.binary(unreal.MaterialExpressionSubtract, hatch, ink_level), stroke_range))
    hatch_fade = g.depth_fade(scene_depth, hatch_fade_start, hatch_fade_end)
    tier_alpha = g.binary(unreal.MaterialExpressionMultiply, g.binary(unreal.MaterialExpressionMultiply, tiers_mask, tier_strength), hatch_fade)
    tier_values = g.lerp(None, strokes, tier_alpha, const_a=1.0)
    coverage = g.binary(unreal.MaterialExpressionMultiply,
                        g.binary(unreal.MaterialExpressionMultiply, g.mask(tier_values, "r"), g.mask(tier_values, "g")),
                        g.mask(tier_values, "b"))
    pencil = g.lerp(graphite_color, None, coverage, const_b=1.0)

    shadow_alpha = g.binary(unreal.MaterialExpressionMultiply, g.binary(unreal.MaterialExpressionMultiply, g.mask(tiers_mask, "r"), shadow_desaturation), hatch_fade)
    muted = g.lerp(scene_color, g.unary(unreal.MaterialExpressionDesaturation, scene_color), shadow_alpha)
    shaded = g.binary(unreal.MaterialExpressionMultiply, muted, pencil)

    # Screen-space ink lines and paper.
    sketch = g.custom("SketchInkAndPaper", SKETCH_HLSL, unreal.CustomMaterialOutputType.CMOT_FLOAT2,
                      ["NoiseTex", "SceneTime", "BoilFPS", "Thickness", "Wobble", "Breakup", "DepthThreshold", "NormalThreshold", "Gain", "PaperScale", "PaperStrength"])
    for source, input_name in ((noise_param, "NoiseTex"), (g.make(unreal.MaterialExpressionTime), "SceneTime"), (boil_fps, "BoilFPS"),
                               (ink_thickness, "Thickness"), (ink_wobble, "Wobble"), (ink_breakup, "Breakup"),
                               (depth_threshold, "DepthThreshold"), (normal_threshold, "NormalThreshold"), (ink_gain, "Gain"),
                               (paper_scale, "PaperScale"), (paper_strength, "PaperStrength")):
        link(source, sketch, input_name)
    ink_fade = g.depth_fade(scene_depth, ink_fade_start, ink_fade_end)
    ink_alpha = g.binary(unreal.MaterialExpressionMultiply, g.binary(unreal.MaterialExpressionMultiply, g.mask(sketch, "r"), ink_opacity), ink_fade)
    on_paper = g.binary(unreal.MaterialExpressionMultiply, shaded, g.mask(sketch, "g"))
    inked = g.lerp(on_paper, ink_color, ink_alpha)

    # Output: saturation, mix with the original, debug view.
    graded = g.lerp(g.unary(unreal.MaterialExpressionDesaturation, inked), inked, saturation)
    drawing = g.lerp(scene_color, graded, effect_amount)
    debug = g.binary(unreal.MaterialExpressionMultiply, tiers_mask, g.unary(unreal.MaterialExpressionOneMinus, ink_alpha))
    final = g.lerp(drawing, debug, debug_view)
    if not mel.connect_material_property(final, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR):
        failures.append("link failed: final -> EmissiveColor")

    mel.layout_material_expressions(material)
    failures.extend("compile: " + message for message in mel.recompile_material(material))
    eal.save_loaded_asset(material)
    report.append("built %s with %d expressions" % (MASTER, mel.get_num_material_expressions(material)))


def verify_master(master):
    """Compile the master for this editor's shader platform and report its cost.

    With -nullrhi nothing compiles, so a clean result proves nothing; the report says so instead of claiming success.
    For a real check run the commandlet with -AllowCommandletRendering, or run the script inside the editor.
    """
    errors = mel.recompile_material(master)
    failures.extend("compile: " + message for message in errors)
    stats = mel.get_statistics(master)
    pixel_instructions = stats.get_editor_property("num_pixel_shader_instructions")
    if pixel_instructions <= 0 and not errors:
        report.append("shaders not compiled in this process (no RHI); compile is unverified")
        return
    report.append("pixel shader: %d instructions, %d samplers, %d texture samples" % (
        pixel_instructions, stats.get_editor_property("num_samplers"), stats.get_editor_property("num_pixel_texture_samples")))


def build_instance():
    if exists(INSTANCE):
        report.append("kept existing " + INSTANCE)
        return
    instance = tools.create_asset("MI_PP_HandDrawn_Default", FOLDER, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    created.append(INSTANCE)
    instance.set_editor_property("parent", unreal.load_asset(MASTER))
    eal.save_loaded_asset(instance)


try:
    build_texture()
    build_master()
    build_instance()
    for asset_path in (TEXTURE, MASTER, INSTANCE):
        asset = unreal.load_asset(asset_path)
        report.append("%s: %s" % (asset_path, "loads (%s)" % type(asset).__name__ if asset else "MISSING"))
    master = unreal.load_asset(MASTER)
    if master:
        report.append("domain=%s blendable_location=%s" % (master.get_editor_property("material_domain"), master.get_editor_property("blendable_location")))
        report.append("scalar parameters: %s" % ", ".join(str(name) for name in mel.get_scalar_parameter_names(master)))
        report.append("vector parameters: %s" % ", ".join(str(name) for name in mel.get_vector_parameter_names(master)))
        report.append("texture parameters: %s" % ", ".join(str(name) for name in mel.get_texture_parameter_names(master)))
        verify_master(master)
    if failures:
        raise RuntimeError("%d link or compile failures" % len(failures))
    report.append("RESULT OK")
except Exception as error:  # noqa: BLE001 - report any authoring failure
    report.extend(failures)
    # Remove anything half-built in this run so a rerun starts clean instead of keeping a broken asset.
    for asset_path in reversed(created):
        if exists(asset_path):
            eal.delete_asset(asset_path)
            report.append("removed incomplete " + asset_path)
    report.append("RESULT FAILED: %r" % (error,))
    report.append(traceback.format_exc())

unreal.log("\n".join(report))
destination = os.environ.get("ALTERANT_HANDDRAWN_REPORT")
if destination:
    with open(destination, "w") as handle:
        handle.write("\n".join(report))
