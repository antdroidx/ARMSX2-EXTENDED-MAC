from pathlib import Path
import re

def edit(path, fn):
    p = Path(path)
    s = p.read_text()
    ns = fn(s)
    if ns == s:
        raise SystemExit(f"No change made to {path}")
    p.write_text(ns)

def repl(s, old, new, label):
    if old not in s:
        raise SystemExit(f"Missing block for {label}")
    return s.replace(old, new, 1)

def repl_all(s, old, new, label, count):
    if s.count(old) != count:
        raise SystemExit(f"Expected {count} blocks for {label}, found {s.count(old)}")
    return s.replace(old, new)

def patch_ir5900(s):
    s = repl(s,
        "static u16 manual_page[Ps2MemSize::MainRam / 4096] = {};\nstatic u8 manual_counter[Ps2MemSize::MainRam / 4096] = {};",
        "static u16 manual_page[Ps2MemSize::TotalRam / 4096] = {};\nstatic u8 manual_counter[Ps2MemSize::TotalRam / 4096] = {};",
        "manual SMC arrays")
    s = repl(s,
        "recLutEntries = (Ps2MemSize::MainRam + Ps2MemSize::Rom + Ps2MemSize::Rom1 + Ps2MemSize::Rom2) / 4;",
        "recLutEntries = (Ps2MemSize::ExposedRam + Ps2MemSize::Rom + Ps2MemSize::Rom1 + Ps2MemSize::Rom2) / 4;",
        "recLutEntries")
    s = repl(s,
        "curpos += (Ps2MemSize::MainRam / 4);",
        "curpos += (Ps2MemSize::ExposedRam / 4);",
        "recRAM advance")
    s = re.sub(
        r"\n\t// MainRam, deliberately .*?\n\tif \(recRAMCopy\.size\(\) != Ps2MemSize::MainRam\)\n\t\trecRAMCopy\.resize\(Ps2MemSize::MainRam\);",
        "\n\t// Keep the ARM64 snapshot/LUT span synchronized with the amount of EE RAM\n"
        "\t// exposed to the guest. This mirrors the x86 recompiler and is required for\n"
        "\t// executing blocks from the 32-128MB devkit region.\n"
        "\tif (recRAMCopy.size() != Ps2MemSize::ExposedRam)\n"
        "\t\trecRAMCopy.resize(Ps2MemSize::ExposedRam);",
        s,
        count=1,
        flags=re.S)
    s = repl(s,
        "iopClearRecLUT(recLutReserve_RAM.data(),\n\t\tPs2MemSize::MainRam + Ps2MemSize::Rom + Ps2MemSize::Rom1 + Ps2MemSize::Rom2);",
        "iopClearRecLUT(recLutReserve_RAM.data(),\n\t\tPs2MemSize::ExposedRam + Ps2MemSize::Rom + Ps2MemSize::Rom1 + Ps2MemSize::Rom2);",
        "clear recLUT size")
    old_map = ("\t// Map EE RAM (32MB, mirrored)\n"
        "\tfor (int i = 0; i < 0x200; i++)\n"
        "\t{\n"
        "\t\tu32 mask = (Ps2MemSize::MainRam / _64kb) - 1;\n"
        "\t\trecLUT_SetPage(recLUT, hwLUT, recRAM, 0x0000, i, i & mask);\n"
        "\t\trecLUT_SetPage(recLUT, hwLUT, recRAM, 0x2000, i, i & mask);\n"
        "\t\trecLUT_SetPage(recLUT, hwLUT, recRAM, 0x3000, i, i & mask);\n"
        "\t\trecLUT_SetPage(recLUT, hwLUT, recRAM, 0x8000, i, i & mask);\n"
        "\t\trecLUT_SetPage(recLUT, hwLUT, recRAM, 0xa000, i, i & mask);\n"
        "\t\trecLUT_SetPage(recLUT, hwLUT, recRAM, 0xb000, i, i & mask);\n"
        "\t\trecLUT_SetPage(recLUT, hwLUT, recRAM, 0xc000, i, i & mask);\n"
        "\t\trecLUT_SetPage(recLUT, hwLUT, recRAM, 0xd000, i, i & mask);\n"
        "\t}\n")
    new_map = ("\t// Map all exposed EE RAM (32MB retail or 128MB devkit), mirrored.\n"
        "\tfor (int i = 0; i < static_cast<int>(Ps2MemSize::ExposedRam / _64kb); i++)\n"
        "\t{\n"
        "\t\trecLUT_SetPage(recLUT, hwLUT, recRAM, 0x0000, i, i);\n"
        "\t\trecLUT_SetPage(recLUT, hwLUT, recRAM, 0x2000, i, i);\n"
        "\t\trecLUT_SetPage(recLUT, hwLUT, recRAM, 0x3000, i, i);\n"
        "\t\trecLUT_SetPage(recLUT, hwLUT, recRAM, 0x8000, i, i);\n"
        "\t\trecLUT_SetPage(recLUT, hwLUT, recRAM, 0xa000, i, i);\n"
        "\t\trecLUT_SetPage(recLUT, hwLUT, recRAM, 0xb000, i, i);\n"
        "\t\trecLUT_SetPage(recLUT, hwLUT, recRAM, 0xc000, i, i);\n"
        "\t\trecLUT_SetPage(recLUT, hwLUT, recRAM, 0xd000, i, i);\n"
        "\t}\n")
    s = repl(s, old_map, new_map, "EE RAM recLUT mapping")
    s = repl(s, "if (HWADDR(pc) <= Ps2MemSize::MainRam)", "if (HWADDR(pc) <= Ps2MemSize::ExposedRam)", "overlap walk bound")
    s = repl(s, "Ps2MemSize::MainRam - oldBlock->startpc", "Ps2MemSize::ExposedRam - oldBlock->startpc", "snapshot clamp")
    if "Ps2MemSize::MainRam" in s:
        raise SystemExit("iR5900-arm64.cpp still contains Ps2MemSize::MainRam")
    return s
edit("pcsx2/arm64/iR5900-arm64.cpp", patch_ir5900)

def patch_memory(s):
    s = repl(s, "u32 ExposedRam = MainRam;", "u32 ExposedRam = TotalRam;", "default ExposedRam")
    s = repl(s, "u32 ExposedIopRam = IopRam;", "u32 ExposedIopRam = TotalIopRam;", "default ExposedIopRam")
    s = repl(s, "static bool s_extra_memory = false;", "static bool s_extra_memory = true;", "default extra memory")
    s = re.sub(
        r"void memSetExtraMemMode\(bool mode\)\n\{.*?\n\ts_extra_memory = mode;",
        "void memSetExtraMemMode(bool mode)\n{\n\t// NEXT 27 test build: hard-enable devkit RAM even if settings contain false.\n\tmode = true;\n\ts_extra_memory = mode;",
        s,
        count=1,
        flags=re.S)
    if "not supported by the ARM64 EE recompiler" in s:
        raise SystemExit("ARM64 extra-memory refusal guard still present")
    return s
edit("pcsx2/Memory.cpp", patch_memory)
edit("pcsx2/Pcsx2Config.cpp", lambda s: repl(s, "ExtraMemory = false;", "ExtraMemory = true;", "CPU default ExtraMemory"))

iop_smc = Path("tests/ctest/core/recompilers/iop_smc_tests.cpp")
iop_smc.write_text(repl_all(
    iop_smc.read_text(),
    '''	ASSERT_EQ(Ps2MemSize::ExposedIopRam, 2u * 1024u * 1024u)
		<< "this test is about mirroring that only exists in the 2MB config";''',
    '''	if (Ps2MemSize::ExposedIopRam != 2u * 1024u * 1024u)
		GTEST_SKIP() << "RAM mirroring only exists in the 2MB IOP config";''',
    "legacy IOP mirror test scope",
    4,
))

# Diagnostic build #2: keep the ARM64 EE recompiler enabled, but force
# all EE memory ops through VTLB softmem. This isolates the remaining
# 128MB problem from the 4GB ARM64 fastmem mapping/backpatch path.
edit("pcsx2/Config.h", lambda s: repl(
    s,
    "#define CHECK_FASTMEM (EmuConfig.Cpu.Recompiler.EnableEE && EmuConfig.Cpu.Recompiler.EnableFastmem)",
    "#define CHECK_FASTMEM (false)",
    "force EE softmem"))
edit("pcsx2/Pcsx2Config.cpp", lambda s: repl(
    s, "EnableFastmem = true;", "EnableFastmem = false;", "default fastmem off"))

gradle = Path("platforms/android/app/build.gradle.kts")
txt = gradle.read_text().replace('version = "3.22.1"', 'version = "3.31.6"')
gradle.write_text(txt)
