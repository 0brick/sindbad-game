import 'dart:typed_data';

import 'package:flutter_scene/gpu.dart' as gpu;
import 'package:flutter_scene/scene.dart';

/// Zieht Tuschekonturen um alles, was in der Szene steht.
class OutlinePass extends CustomRenderPass {
  OutlinePass(this._shader);

  static Future<OutlinePass?> load() async {
    final library = await gpu.loadShaderLibraryAsync(await gpu.resolveShaderBundleKey('sindbad', package: 'sindbad'));
    final shader = library?['KonturFragment'];
    return shader == null ? null : OutlinePass(shader);
  }

  final gpu.Shader _shader;
  double strength = .8, width = 1, far = 62;

  @override
  String get name => 'kontur';
  @override
  RenderStage get stage => RenderStage.afterToneMapping;
  @override
  Set<RenderInput> get inputs => const {RenderInput.depth, RenderInput.normals};

  @override
  void execute(RenderPassContext context) {
    final depth = context.sceneDepthLinear;
    if (depth == null) return;
    final size = context.dimensions;
    context.applyShader(
      _shader,
      textures: {'tiefe': depth},
      samplers: {'tiefe': gpu.SamplerOptions()},
      uniforms: {'KonturInfo': ByteData.sublistView(Float32List.fromList([width / size.width, width / size.height, strength, far]))},
    );
  }
}
