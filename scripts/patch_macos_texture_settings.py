"""Expose Extended's persisted Auto/Legacy/Current setting in the Qt frontend."""
from pathlib import Path
from patch_legacy_opacity import once

COMBO = '''      <item row="4" column="0">
       <widget class="QLabel" name="textureReplacementMethodLabel">
        <property name="text"><string>Texture Replacement Method:</string></property>
        <property name="buddy"><cstring>textureReplacementMethod</cstring></property>
       </widget>
      </item>
      <item row="4" column="1">
       <widget class="QComboBox" name="textureReplacementMethod">
        <property name="toolTip"><string>Auto uses Legacy for NCAA Football 06/NEXT and Current for other games. Changing the method restarts the graphics renderer.</string></property>
        <item><property name="text"><string>Auto</string></property></item>
        <item><property name="text"><string>Legacy</string></property></item>
        <item><property name="text"><string>Current ARMSX2</string></property></item>
       </widget>
      </item>
'''
BINDING = '\tSettingWidgetBinder::BindWidgetToIntSetting(sif, m_texture.textureReplacementMethod, "EmuCore/GS", "TextureReplacementMethod", 0);'


def patch(root=Path('.')):
    base = root / 'pcsx2-qt/Settings'
    ui_path = base / 'GraphicsTextureReplacementSettingsTab.ui'
    cpp_path = base / 'GraphicsSettingsWidget.cpp'
    ui, cpp = ui_path.read_text(), cpp_path.read_text()
    anchor = '     <layout class="QGridLayout" name="textureOptionLayout">\n'
    ui = once(ui, anchor, anchor + COMBO)
    ui = once(ui, '  <tabstop>texturesDirectory</tabstop>',
              '  <tabstop>textureReplacementMethod</tabstop>\n  <tabstop>texturesDirectory</tabstop>')
    anchor = '\tSettingWidgetBinder::BindWidgetToBoolSetting(sif, m_texture.loadTextureReplacements, "EmuCore/GS", "LoadTextureReplacements", false);'
    cpp = once(cpp, anchor, anchor + '\n' + BINDING)
    ui_path.write_text(ui)
    cpp_path.write_text(cpp)


if __name__ == '__main__':
    patch()
    print('Qt texture settings expose Auto, Legacy and Current per game or globally')
