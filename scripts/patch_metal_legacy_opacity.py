"""Carry Android 0.2.7's Legacy replacement blend factor into native Metal."""
from pathlib import Path
from patch_legacy_opacity import once

METAL_HELPER = '''float LegacyOpacityFactor(float factor)
{
	return min(factor, 1.0f);
}

'''
METAL_USE = '''			// Match the Vulkan/OpenGL Legacy policy; alpha tests and stored alpha
			// still use the original sampled/modulated value.
			if (PS_LEGACY_OPACITY)
				C = LegacyOpacityFactor(C);

'''
CONSTANT = 'GSMTLConstantIndex_PS_LEGACY_OPACITY'
DECLARATION = f'constant bool PS_LEGACY_OPACITY [[function_constant({CONSTANT})]];'
SETTER = f'\t\tsetFnConstantB(m_fn_constants, pssel.legacy_opacity, {CONSTANT});'


def patch(root=Path('.')):
    base = root / 'pcsx2/GS/Renderers/Metal'
    paths = [base / name for name in ('GSMTLSharedHeader.h', 'GSDeviceMTL.mm', 'tfx.metal')]
    header, device, shader = [p.read_text(encoding='utf-8') for p in paths]
    header = once(header, '\tGSMTLConstantIndex_PS_ROV_DEPTH,',
                  '\tGSMTLConstantIndex_PS_ROV_DEPTH,\n\t' + CONSTANT + ',')
    anchor = '\t\tsetFnConstantI(m_fn_constants, pssel.blend_a,               GSMTLConstantIndex_PS_BLEND_A);'
    device = once(device, anchor, SETTER + '\n' + anchor)
    anchor = 'using GSShader::VSExpand;'
    shader = once(shader, anchor, DECLARATION + '\n\n' + METAL_HELPER + anchor)
    anchor = '\t\t\t// As/Af clamp alpha for Blend mix'
    shader = once(shader, anchor, METAL_USE + anchor)
    for path, source in zip(paths, (header, device, shader)):
        path.write_text(source, encoding='utf-8')


if __name__ == '__main__':
    patch()
    print('Native Metal Legacy replacement opacity matches Android 0.2.7')
