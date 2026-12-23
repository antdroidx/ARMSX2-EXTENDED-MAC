"""Check Metal specialization/cache wiring and exercise its actual factor helper."""
from pathlib import Path
import subprocess
import tempfile
from patch_conservative_gs import function
from patch_metal_legacy_opacity import CONSTANT, DECLARATION, SETTER, METAL_HELPER, METAL_USE
from verify_legacy_opacity import generated_harness as glsl_harness


def generated_harness(root=Path('.')):
    base = root / 'pcsx2/GS/Renderers/Metal'
    header = (base / 'GSMTLSharedHeader.h').read_text(encoding='utf-8')
    device = (base / 'GSDeviceMTL.mm').read_text(encoding='utf-8')
    shader = (base / 'tfx.metal').read_text(encoding='utf-8')
    assert header.count(CONSTANT) == 1
    assert header.index('GSMTLConstantIndex_PS_ROV_DEPTH,') < header.index(CONSTANT)
    assert SETTER in device and DECLARATION in shader
    pipeline = function(device, 'void GSDeviceMTL::MRESetHWPipelineState(')
    assert 'm_hw_ps.find(pssel)' in pipeline
    assert 'm_hw_ps.insert(std::make_pair(pssel,' in pipeline
    assert pipeline.index(SETTER) < pipeline.index('LoadShader(eft ?')
    selector = (root / 'pcsx2/GS/Renderers/Common/GSDevice.h').read_text(encoding='utf-8')
    assert '(key_lo == rhs.key_lo && key_hi == rhs.key_hi)' in selector
    assert 'HashCombine(h, p.key_lo, p.key_hi);' in selector
    assert METAL_HELPER in shader and METAL_USE in shader
    blend = function(shader, 'void ps_blend(')
    assert blend.index('float  C = pick(') < blend.index(METAL_USE) < blend.index('float C_clamped = C;')
    assert blend.index(METAL_USE) < blend.index('Color.rgb = trunc((A - B) * C + D);')
    # Run the same independent interpolation/reference cases as Android against
    # the exact Metal helper, including modulation and all 256 texture alphas.
    helper = function(shader, 'float LegacyOpacityFactor(').replace('min(', 'std::min(')
    glsl = function((root / 'bin/resources/shaders/vulkan/tfx.glsl').read_text(), 'float LegacyOpacityFactor(')
    return glsl_harness(root).replace(glsl.replace('min(', 'std::min('), helper, 1)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        cpp = Path(tmp) / 'metal-opacity.cpp'
        exe = Path(tmp) / 'metal-opacity-test'
        cpp.write_text(generated_harness())
        subprocess.run(['c++', '-std=c++17', '-Wall', '-Wextra', '-Werror', str(cpp), '-o', str(exe)], check=True)
        subprocess.run([str(exe)], check=True, timeout=20)
    print('Metal opacity: specialization, complete selector cache key and interpolation cases passed')
