# Xiaomi Redmi Note 7 / Redmi Note 7S (`lavender`) — Cheip OS port

**Port status: `port` — research completed for the first remote kernel/device package build; hardware bring-up has not started.**  
**Maintainer:** `kr-ndv`  
**Hardware testing:** not started  
**Cheip OS boot test:** not performed

## Target and confirmed handset identity

- User's retail target: Xiaomi Redmi Note 7S (India)
- Device codename reported by the handset: `lavender`
- Android model properties: `Redmi Note 7` (model, vendor model and ODM model)
- Board / SoC: Qualcomm Snapdragon 660 / SDM660
- CPU architecture: `aarch64`
- GPU: Qualcomm Adreno 512
- RAM: approximately 4 GB (Android `MemTotal` report: 3,742,680 kB)
- Display mode: 1080 × 2340 at 420 dpi

The model and codename properties are consistent across the supplied read-only Android report and subsequent `getprop` output. The exact retail Note 7 vs Note 7S distinction is not independently proven; custom ROM properties can be normalized. This distinction does not change the current Linux target because both are being investigated as `lavender`. Do not use these software properties as proof of the physical display panel.

## Handset display panel identification — 2026-12-09

The running Android kernel command line collected from this handset contains:

```
mdss_dsi_nt36672a_shenchao_fhdplus_video
```

This is strong device-side evidence that the handset is using the Shenchao NT36672A FHD+ video-mode panel configuration. The panel-specific postmarketOS package to investigate first is therefore `device-xiaomi-lavender-kernel-shenchao`; do not select BOE or Tianma without contrary hardware evidence.

The upstream pmaports change that introduced the Shenchao variant states that it uses the same panel driver as the Tianma variant (its modules-initfs file is a symlink to the Tianma variant's file) and switches display support to the Qualcomm DPU driver rather than MDP5. This is relevant when reviewing kernel modules and device-tree configuration; it does not mean the BOE package is interchangeable.

A follow-up read of `/sys/class/graphics/fb0/name` and `/sys/class/graphics/fb0/modes` from the unprivileged Android shell returned `Permission denied`. This does not invalidate the kernel-command-line identification. The Android shell also lacks the Windows `findstr` utility; use Android's `grep` if further filtering is needed.

## Existing postmarketOS support — verified 2026-12-09

Nura's current postmarketOS package index publishes:

- `device-xiaomi-lavender` version `7-r2`, AArch64; package description: Xiaomi Redmi Note 7.
- Three separate panel packages, all version `7-r2`: `device-xiaomi-lavender-kernel-boe`, `device-xiaomi-lavender-kernel-shenchao`, and `device-xiaomi-lavender-kernel-tianma`.
- `linux-postmarketos-qcom-sdm660` version `7.2.15-r2`, described as a close-to-mainline kernel for Qualcomm Snapdragon 660 (Nura main package record, built 2026-11-18).

These are published packages, not proof that a prebuilt image exists for this handset or that every subsystem works on this specific unit. The package build records show the device and panel packages were built 2026-10-11; the current Nura main page reports the SDM660 kernel package as `7.2.15-r2` (built 2026-11-18).

The 2024 postmarketOS hardware-enablement merge request documents a major improvement over the original 2020 port: GPU acceleration, panel variants, modem, Wi-Fi and Bluetooth support were added to the lavender/SDM660 work. It describes two device-tree panel variants (Tianma and BOE) in that change; the current package index additionally exposes a Shenchao-specific package. Treat panel package names as choices that must be matched to the actual panel, not interchangeable options.

The current upstream `lk2nd` supported-device list does not list Redmi Note 7 / `lavender` or SDM660. Therefore, **do not assume lk2nd is a ready-made boot path** for this phone. A custom lk2nd port would be a separate boot-chain project and is not the default plan.

The user's Android report identifies an Android vendor kernel `4.19.325`; this is not the postmarketOS SDM660 kernel. The existence of the close-to-mainline kernel package is encouraging, but booting it on the actual phone remains untested.

## Device package dependency research — 2026-12-09

Nura's current `device-xiaomi-lavender` package page lists these runtime/build dependencies:

- `firmware-xiaomi-lavender` (proprietary firmware package)
- `firmware-qcom-adreno-a530` (GPU firmware package)
- `mkbootimg` (external dependency)
- `msm-firmware-loader`
- `postmarketos-base`
- `soc-qcom-sdm660`
- `soc-qcom-sdm660-rproc`

The SDM660 SoC package provides an Adreno quirk script. The upstream pmaports history records that the lavender firmware package is needed for Wi-Fi and GPU support; the SoC remoteproc stack is part of the Wi-Fi/modem/Bluetooth enablement. These are dependency leads, not a guarantee that those radios or GPU work on this handset.

The firmware package is marked proprietary. Do not copy its firmware files into this repository or redistribute them. Consume the supported postmarketOS package through its normal build/package mechanism if licensing and repository policy permit.

The Shenchao panel package depends on `linux-postmarketos-qcom-sdm660`. Its package metadata describes it as the Redmi Note 7 Shenchao-panel variant. The published package-content index lists four installed paths: `/usr/share/deviceinfo/device-xiaomi-lavender-kernel-shenchao`, `/usr/share/deviceinfo/deviceinfo`, `/usr/share/mkinitfs/files/00-device-xiaomi-lavender-modules.files`, and `/usr/share/mkinitfs/modules/00-device-xiaomi-lavender.modules`. The public pmaports source snapshot inspected for this research contains the matching Shenchao module list: `msm`, `novatek-nvt-ts`, `panel-novatek-nt36672a`, `pmi8998_fg`, `qcom_smbx`, and `qcom-spmi-rradc`. Its Shenchao and Tianma module lists are identical in that snapshot. The base package's `kernel-cmdline.conf` contains `msm.prefer_mdp5=false`. These source files came from a public mirror whose kernel recipe is older than the currently published Nura kernel, so confirm the current upstream file contents before using them to generate a final image.

## Shenchao DTS and driver cross-check — 2026-12-09

The current SDM660 kernel branch `qcom-sdm660-7.2.15` was inspected directly. Its `sdm660-xiaomi-lavender-shenchao.dts` includes the common lavender platform DTS and identifies the board as `xiaomi,lavender-shenchao`. The Shenchao-specific nodes specify:

- Novatek NT36672A touchscreen on `blsp_i2c1`, with `touchscreen-size-x = 1080` and `touchscreen-size-y = 2340`.
- Touch interrupt on TLMM GPIO 67 and reset on TLMM GPIO 66.
- Panel compatible strings `shenchao,fhdplus-video` and `novatek,nt36672a`.
- Panel and touchscreen I/O supply references to `vreg_l11a_1p8`; panel positive/negative supplies reference `lcdb_fixed`.

The matching 7.2.15 kernel `sdm660_defconfig` enables `CONFIG_DRM_MSM=m`, `CONFIG_DRM_PANEL_NOVATEK_NT36672A=m`, and `CONFIG_TOUCHSCREEN_NOVATEK_NVT_TS=m`. The panel driver explicitly checks for `shenchao,fhdplus-video` and applies Shenchao-specific initialization commands. The touchscreen driver is built as a module. This is a coherent source-level match between the handset's `/proc/cmdline` panel marker, the selected Shenchao DTS, and the kernel configuration. It still does not prove display or touch functionality on the user's handset until it boots and is physically tested.

## Detailed deviceinfo and kernel-output review — 2026-12-09

A publicly mirrored pmaports device recipe exposes the lavender deviceinfo values used by its Android/fastboot-oriented port. This is a source snapshot, not yet verified byte-for-byte against the live GitLab source revision used for Nura's current build:

- Shenchao DTB selector: `qcom/sdm660-xiaomi-lavender-shenchao`; BOE and Tianma selectors are separately named.
- `deviceinfo_append_dtb="true"`, `deviceinfo_arch="aarch64"`, display 1080 × 2340.
- `deviceinfo_flash_method="fastboot"`, `deviceinfo_flash_kernel_on_update="true"`, `deviceinfo_flash_fastboot_partition_vbmeta="vbmeta"`.
- `deviceinfo_generate_bootimg="true"`, `deviceinfo_generate_extlinux_config="true"`, `deviceinfo_flash_sparse="true"`.
- Legacy Android boot-image address values in that snapshot: base `0x00000000`, kernel `0x00008000`, ramdisk `0x01000000`, second `0x00f00000`, tags `0x00000100`, page size `4096`.

The `devicepkg-dev` helper source shows how the kernel subpackage selects the suffixed deviceinfo values, installs the chosen initramfs module list and replaces the generic deviceinfo symlink. The Shenchao module list includes the Novatek touchscreen and NT36672A panel modules plus Qualcomm/PMI power-related modules. This tells us what the reference port intends to load early; it is not proof that every corresponding device works.

The current Nura kernel package is `7.2.15-r2`, built 2026-11-18. Its published contents include `/boot/vmlinuz`, `/boot/vmlinuz.efi`, and all three lavender DTBs: `sdm660-xiaomi-lavender-boe.dtb`, `sdm660-xiaomi-lavender-shenchao.dtb`, and `sdm660-xiaomi-lavender-tianma.dtb`. The public `sdm660-mainline/linux` branch `qcom-sdm660-7.2.15` reports kernel version 7.2.15 in its Makefile and includes the Shenchao DTS. That DTS declares the Novatek NT36672A touchscreen and `shenchao,fhdplus-video` panel with 1080 × 2340 coordinates. The current binary kernel package therefore aligns with the device-side Shenchao evidence. This still does not prove that a generated boot image matches the handset's bootloader expectations. The same branch's `sdm660_defconfig` sets `CONFIG_TOUCHSCREEN_NOVATEK_NVT_TS=m`, `CONFIG_DRM_PANEL_NOVATEK_NT36672A=m`, `CONFIG_DRM=y` and `CONFIG_DRM_MSM=m`. Its Makefile maps the panel option to `panel-novatek-nt36672a.ko`; the touchscreen driver identifies as `novatek-nvt-ts`. These names align with the published Shenchao initramfs module list. The final postmarketOS build config still must be checked before building.

The older mirrored kernel recipe (6.17.4) uses the SDM660 mainline kernel source tree, builds `Image.gz`, installs it as `/boot/vmlinuz`, also installs `vmlinuz.efi`, and installs DTBs and kernel modules. Because Nura has since published 7.2.15-r2, treat the older recipe only as an explanation of the packaging pattern, not as the version to build.

The mirror provenance is now explicit: `pmOS-comet/pmaports` has one `master` branch whose latest commit is `ef3e996` dated 2026-03-11; it is a workspace snapshot, not the live Nura pmaports tree. The live Nura package page exposes a `-dirty` source commit label and points to `gitlab.postmarketos.org`, whose source browser was not accessible during this research. Therefore the current 7.2.15 APKBUILD and exact current `mkbootimg` build arguments remain unavailable for direct inspection. Use the current pmbootstrap-generated configuration and package, then validate the resulting image locally rather than copying the old mirror recipe.

**Boot-image facts still not established:** the current exact mkbootimg arguments/header version, OS version/patch-level fields, stock boot image header format, exact partition name for any kernel write, whether `fastboot boot` is supported, and the actual bootloader's ability to accept the resulting image. These require the live build recipe and/or inspection of this handset's stock boot image and Fastboot behavior. The deviceinfo's `fastboot` flash method is not evidence that temporary boot is supported.

Xiaomi's launch-era Redmi Note 7 software was Android 9 (Pie), while this handset's supplied report identifies a later MIUI 12.5 Android 10 vendor base. AOSP specifies boot header v1 for devices launched with Android 9 and v2 for devices launched with Android 10. Therefore, do not infer header v2 solely from the later Android 10 vendor fingerprint: v1 is the more relevant initial hypothesis for this device family. The actual stock/recovery boot image must still be analyzed before selecting any output header version.

## Stock boot image and firmware-region checks — 2026-12-09

The supplied Android report previously exposed a vendor fingerprint resembling `MIUI 12.5.3.0.QFGMIXM`, a Global Android 10 build identifier. AOSP specifies Android 10 boot images use header version 2, so v2 is a useful expectation if that vendor fingerprint accurately represents the stock vendor baseline. The actual boot image used by the installed custom ROM has not been inspected and may differ. Use `pmbootstrap bootimg_analyze` on the actual boot image or recovery image before selecting `mkbootimg` settings.

There is a regional firmware mismatch to resolve before selecting a stock recovery package: the handset is described by the user as a Redmi Note 7S sold in India, while the report's vendor fingerprint ends in `MIXM` (Global). Firmware listings show a separate India `QFGINXM` build for Redmi Note 7 / 7S. Do not restore a Global ROM solely because the old vendor property appears in the report. Confirm the phone's full current build string and original region first. No regional stock image has been downloaded or selected.

## Boot and partition reference cross-check — 2026-12-09

The TeamWin TWRP device tree for lavender (Android 9 branch) lists boot, recovery, dtbo, vbmeta, persist, modemst1, modemst2, fsc and fsg in its recovery fstab. Its BoardConfig records 64 MiB boot and recovery sizes, page size 4096, base 0x00000000, tags offset 0x00000100 and ramdisk offset 0x01000000. The LineageOS lineage-20 device tree separately declares BOARD_KERNEL_SEPARATED_DTBO, an 8 MiB DTBO partition and AVB enabled. These are community Android build references, not a live dump from this handset; the actual partition table and verified-boot behaviour must be checked read-only before any image write. In particular, do not treat the old partition sizes or offsets as confirmed current device values.

## Current Nura build recipe verified — 2026-12-09

The current public pmaports `main` recipe has now been inspected directly. The lavender device package is `7-r2` and exposes BOE, Shenchao and Tianma kernel subpackages. Each depends on `linux-postmarketos-qcom-sdm660`. Its deviceinfo has an explicit Shenchao DTB, enables DTB append and Android boot-image generation, and declares Fastboot as the generic flash method. The image-generation offsets and 4096-byte page size are recorded in [BUILD-PLAN.md](BUILD-PLAN.md); they are build recipe values, not confirmation that the generated image can be flashed to this particular phone.

The matching SDM660 kernel package is `7.2.15-r2`. Its published kernel config enables the MSM DRM driver with DPU and MDP5 support, MIPI DSI, the Novatek NT36672A panel module, the Novatek touchscreen module and the Qualcomm SPMI RRADC module. The Shenchao initramfs module list matches those device requirements. The kernel command-line config also specifies `msm.prefer_mdp5=false`; retain this upstream setting unless a tested reason to change it is found. This provides strong source/configuration evidence for the display and touch stack, but no on-device postmarketOS display or touch test has been completed.

The deviceinfo also declares `vbmeta` as the AVB partition for a custom vbmeta image with verity disabled, according to Nura's deviceinfo reference. This is a potentially consequential write, not a routine step. Do not run `pmbootstrap flasher flash_vbmeta` for initial bring-up. Inspect the phone's actual AVB state and the generated action plan first. The existence of `pmbootstrap flasher boot` likewise does not prove this handset supports temporary Fastboot boot. See [BUILD-PLAN.md](BUILD-PLAN.md) for the exact recipe links and pre-build verification steps.

## Boot-image strategy research — 2026-12-09

The published postmarketOS device-package metadata shows that the lavender device package depends on `mkbootimg` and the SDM660 kernel package. A pmaports recipe history also shows the deviceinfo selecting a Qualcomm SDM660 lavender DTB, enabling DTB append, and enabling kernel flashing on update. This establishes that the maintained port is designed around the Android boot-image/deviceinfo workflow; it does not by itself prove that a generated image can be safely booted on this handset.

The current Shenchao panel package is a separate device subpackage that depends on `linux-postmarketos-qcom-sdm660`. Its published package contents include a Shenchao-specific deviceinfo fragment and initramfs module/file lists. The current packaged kernel configuration enables both MSM MDP5 and DPU support, while the device kernel command-line fragment sets `msm.prefer_mdp5=false`; the Shenchao and Tianma variants share the same initramfs module list.

**Working hypothesis:** first investigate a standard Android boot-image path using the maintained SDM660 kernel and Shenchao device package. Do not design or build a custom lk2nd port unless the actual boot-image path proves unavailable. This is a hypothesis, not a verified boot procedure.

Before any device write or test boot, verify from the exact current pmaports recipe and the handset itself:
- boot image header/version and generated mkbootimg arguments (the recipe specifies offsets and page size but not a confirmed compatible header version);
- kernel image format and appended DTB selection;
- base, offsets, page size, cmdline and any vendor_boot/init_boot requirements;
- whether the target boot partition accepts a temporary boot or requires a partition write;
- exact partition names and recovery/restore procedure for this handset;
- whether the generated vbmeta action is required at all. The generic deviceinfo names a vbmeta partition, but no vbmeta write is approved.

The user has now directly confirmed that the bootloader is unlocked and the handset enters bootloader Fastboot mode (not Android userspace FastbootD). Treat these as user-confirmed facts. The earlier ADB report's contradictory green/locked properties are therefore stale clues from Android, not grounds to question the user's direct Fastboot verification. This confirmation does not establish `fastboot boot` support or boot-image compatibility.

## Live handset report — 2026-12-09

A read-only ADB report has now been collected from the actual handset. It confirms `lavender`, Redmi Note 7, Qualcomm SDM660 and ARM64. The kernel command line explicitly selects the Shenchao NT36672A panel and reports DTBO index 7; that index is recorded as a boot-time clue, not a new-image DTB selection instruction.

The live partition map includes single `boot` and `recovery` partitions, `dtbo`/`dtbobak`, `vbmeta`/`vbmetabak), plus `persist`, `modemst1`, `modemst2`, `fsc` and `fsg`. No A/B boot partition names or slot suffix were reported, supporting a non-A/B layout. Partition sizes and contents remain unknown.

System/vendor properties report Android 17 / SDK 37 but fingerprints retain an Android 10-era `QFGMIXM` string and vendor API level 28. These values conflict; custom-ROM properties may be inherited or rewritten. Do not use them alone to select a ROM region or boot-image header.

Boot-state evidence is contradictory: Android properties say verified boot green and locked, while the raw kernel command line says `androidboot.verifiedbootstate=orange`. AOSP defines orange as unlocked and green as locked/OEM-verified. Therefore the actual bootloader state remains **unverified** until read-only Fastboot queries can be obtained. No lock/unlock or flashing command is authorized.

The raw report is intentionally not committed because the kernel command line contains device-unique identifiers. Sanitized interpretation and follow-up checks are recorded in [BUILD-PLAN.md](BUILD-PLAN.md).

## Boot and install status

- The user has confirmed that the bootloader is unlocked and the phone enters bootloader Fastboot mode (not FastbootD). Read-only Fastboot communication from the PC has also been confirmed. Do not repeat the basic codename, unlock or mode checks.
- The maintained Nura lavender package recipe uses an Android boot-image workflow and Fastboot as its generic flash method. This does not prove that this handset supports `fastboot boot`, nor does it authorize a partition write.
- The Shenchao NT36672A panel variant is selected for the first build based on the handset's live kernel command line.
- No postmarketOS image has yet been validated or booted on this handset. Third-party recovery ZIPs remain untrusted and must not be flashed; see [BUILD-PLAN.md](BUILD-PLAN.md).
- Preserve all sensitive partitions and do not perform any phone write until the image, partition target, backup and recovery path have been independently reviewed and separately approved.

## Bring-up status on this handset

No subsystem is marked as working until tested on this exact phone.

| Subsystem | Status |
|---|---|
| Boot chain / postmarketOS boot | Not tested; boot method unverified |
| Display and backlight | Not tested; Shenchao NT36672A configuration indicated by kernel cmdline |
| Touchscreen | Not tested |
| USB networking / SSH | Not tested |
| Battery and charging | Not tested |
| Wi-Fi and Bluetooth | Not tested |
| GPU / DRM / Mesa | Not tested |
| Sensors | Not tested |
| Modem, calls and SMS | Not tested |
| Audio | Not tested |
| Cameras | Not tested |
| Suspend / resume | Not tested |

## Initial Cheip OS integration groundwork — 2026-12-09

A draft `device.json` has now been added with `status: port`, `arch: aarch64`, `pmos_device: xiaomi-lavender`, no claimed working subsystems, and `install: null` pending verification. The `missing` entries deliberately mean **not yet verified** in this initial metadata; they are not claims that the hardware is broken. No `install.json`, kernel package, device tree patch, boot script or installer match rules have been added because the actual install and boot method has not been proven.

Xiaomi's official Redmi Note 7 India specifications list eMMC 5.1 storage, Snapdragon 660 and Adreno 512. This identifies the storage technology, but does not identify the target phone's partition map or an installation sequence.

## Cheip OS integration constraints

Cheip OS's `docs/PORTING.md` requires plain postmarketOS to boot first, followed by hardware bring-up in the documented order. Only after that should Cheip OS packages be added.

The repository's `docs/OTA.md` currently marks device-kernel build/sign integration and one-image-per-device installer integration as unfinished. Therefore this port should not add speculative Cheip OS kernel packaging or installer metadata yet. First establish a working postmarketOS boot and document the exact device install method.

## Safety and repository boundaries

- Keep all device-specific Cheip OS changes inside this directory.
- Do not add proprietary firmware blobs, private keys, stock images, raw partition dumps, or private logs to Git.
- Keep stock images, partition dumps, logs that may contain identifiers, and other device captures outside the repository.
- Do not flash, erase, format, unlock, or write to phone partitions until the exact boot path, backups and recovery route have been checked and the user has approved the operation.
- Do not claim a subsystem is working, set a `tested` release version, or mark this port ready without real device testing.
- Do not copy the Poco F1 (`beryllium`) port: it is an SDM845 device, not SDM660.

## Next steps

See [BUILD-PLAN.md](BUILD-PLAN.md) for the staged host-side build procedure and the unresolved boot/recovery checks.

See [PHONE-READONLY-CHECKS.md](PHONE-READONLY-CHECKS.md) for the non-writing Android/OrangeFox inspection commands used to collect the real partition names and boot properties.

1. When the PC is online, compare its checked-out pmaports `main` commit with the public source mirror snapshot documented here and confirm package versions have not changed.
2. Obtain and inspect this handset's current and stock boot images; confirm its partition map and whether its bootloader supports temporary boot. The published deviceinfo specifies Android boot-image generation and a generic Fastboot flash method, but does not prove that temporary boot is supported or that a vbmeta write is safe.
3. Diagnose the Windows Fastboot connection for read-only product/unlock queries; the user reports an unlocked bootloader, so do not start an unlock procedure.
4. Complete personal-data and stock-firmware backup planning and confirm a tested recovery route.
5. When the PC has internet access and a suitable Linux build environment, select Nura `edge`, initialize `xiaomi-lavender`, explicitly choose the `shenchao` kernel variant, inspect `deviceinfo_parse`, and build a plain console image using the existing SDM660 kernel support.
6. Boot plain postmarketOS first; only then bring up and test hardware in the order specified in `docs/PORTING.md`.
7. Integrate Cheip OS only after the postmarketOS base is stable and the Cheip OS kernel/image pipeline gaps are addressed.

## Research references

- [Nura: device-xiaomi-lavender 7-r2](https://pkgs.nura.eco/package/main/postmarketos/aarch64/device-xiaomi-lavender)
- [Nura: BOE panel package 7-r2](https://pkgs.nura.eco/package/main/postmarketos/aarch64/device-xiaomi-lavender-kernel-boe)
- [Nura: Shenchao panel package 7-r2](https://pkgs.nura.eco/package/main/postmarketos/aarch64/device-xiaomi-lavender-kernel-shenchao)
- [Nura: Tianma panel package 7-r2](https://pkgs.nura.eco/package/main/postmarketos/aarch64/device-xiaomi-lavender-kernel-tianma)
- [Nura: SDM660 close-to-mainline kernel 7.2.15-r2](https://pkgs.nura.eco/package/main/postmarketos/aarch64/linux-postmarketos-qcom-sdm660)
- [Nura: current SDM660 kernel package contents](https://pkgs.nura.eco/contents?arch=aarch64&branch=main&file=&name=linux-postmarketos-qcom-sdm660&page=1&path=&repo=postmarketos)
- [Xiaomi India: Redmi Note 7 specifications (eMMC 5.1)](https://www.mi.com/in/redmi-note-7/specs/)
- [Public pmaports snapshot mirror (latest commit 2026-03-11; not the current Nura source tree)](https://github.com/pmOS-comet/pmaports/tree/master/device/testing/device-xiaomi-lavender)
- [pmbootstrap usage, bootimg_analyze and image export documentation](https://docs.nura.eco/pmbootstrap/main/usage.html)
- [AOSP boot image header versions](https://source.android.com/docs/core/architecture/bootloader/boot-image-header)
- [Redmi Note 7 / 7S regional firmware reference (region builds)](https://xmfirmwareupdater.com/miui/lavender/)
- [TeamWin lavender recovery fstab](https://github.com/TeamWin/android_device_xiaomi_lavender/blob/android-9.0/recovery.fstab)
- [TeamWin lavender recovery BoardConfig](https://github.com/TeamWin/android_device_xiaomi_lavender/blob/android-9.0/BoardConfig.mk)
- [LineageOS lavender BoardConfig (AVB and separate DTBO reference)](https://github.com/LineageOS/android_device_xiaomi_lavender/blob/lineage-20/BoardConfig.mk)
- [Redmi Note 7 launch-era Android 9 software confirmation](https://www.indiatoday.in/technology/android-os/story/xiaomi-reveals-full-list-of-mi-and-redmi-phones-to-get-android-9-pie-update-check-if-your-phone-is-there-1477936-2019-03-14)
- [Nura: Shenchao package contents index](https://pkgs.nura.eco/contents?arch=aarch64&branch=main&file=&name=device-xiaomi-lavender-kernel-shenchao&page=1&path=&repo=postmarketos)
- [Unverified third-party SourceForge lavender recovery ZIP listing — do not flash](https://sourceforge.net/projects/lavender-postmarketos-builds/)
- [postmarketOS lavender hardware enablement history, MR 4897](https://gitlab.com/postmarketOS/pmaports/-/merge_requests/4897)
- [Original postmarketOS lavender port history, MR 1095](https://gitlab.com/postmarketOS/pmaports/-/merge_requests/1095)
- [SDM660 kernel source branch 7.2.15](https://github.com/sdm660-mainline/linux/tree/qcom-sdm660-7.2.15)
- [SDM660 Shenchao device tree source](https://github.com/sdm660-mainline/linux/blob/qcom-sdm660-7.2.15/arch/arm64/boot/dts/qcom/sdm660-xiaomi-lavender-shenchao.dts)
- [Current Nura lavender device APKBUILD](https://github.com/external-mirrors/pmaports/blob/main/device/testing/device-xiaomi-lavender/APKBUILD)
- [Current Nura lavender deviceinfo](https://github.com/external-mirrors/pmaports/blob/main/device/testing/device-xiaomi-lavender/deviceinfo)
- [Nura deviceinfo reference — vbmeta setting semantics](https://docs.nura.eco/pmaports/main/packaging/device-packages/deviceinfo-reference.html)
- [Current Shenchao initramfs modules](https://github.com/external-mirrors/pmaports/blob/main/device/testing/device-xiaomi-lavender/modules-initfs.shenchao)
- [Current SDM660 kernel APKBUILD](https://github.com/external-mirrors/pmaports/blob/main/device/testing/linux-postmarketos-qcom-sdm660/APKBUILD)
- [Current SDM660 packaged kernel config](https://github.com/external-mirrors/pmaports/blob/main/device/testing/linux-postmarketos-qcom-sdm660/config-postmarketos-qcom-sdm660.aarch64)
- [SDM660 kernel defconfig](https://github.com/sdm660-mainline/linux/blob/qcom-sdm660-7.2.15/arch/arm64/configs/sdm660_defconfig)
- [NT36672A panel module mapping](https://github.com/sdm660-mainline/linux/blob/qcom-sdm660-7.2.15/drivers/gpu/drm/panel/Makefile)
- [Novatek touchscreen driver](https://github.com/sdm660-mainline/linux/blob/qcom-sdm660-7.2.15/drivers/input/touchscreen/novatek-nvt-ts.c)
- [Novatek NT36672A DRM panel driver](https://github.com/sdm660-mainline/linux/blob/qcom-sdm660-7.2.15/drivers/gpu/drm/panel/panel-novatek-nt36672a.c)
- [Upstream Linux device tree: sdm660-xiaomi-lavender.dts](https://linux.googlesource.com/linux/kernel/git/torvalds/linux/+/refs/heads/master/arch/arm64/boot/dts/qcom/sdm660-xiaomi-lavender.dts)
- [Upstream DRM panel-driver work for Shenchao and Tianma NT36672A panels](https://repo.or.cz/drm/drm-tip.git/commit/8258a37702b9b9cf27f5c0ea07625e3e6bd74f5a)
- [Current lk2nd supported-device list](https://github.com/msm8916-mainline/lk2nd/blob/main/Documentation/devices.md)
- [LineageOS device information for lavender](https://lineageos.github.io/lineage_wiki/devices/lavender/)


## Remote package build status — 2026-12-10

A GitHub Actions workflow is configured to build the Nura SDM660 kernel and lavender Shenchao device APK packages on a hosted Ubuntu runner. The first runs stopped before compilation because the automated pmbootstrap initializer did not handle a line-wrapped work-directory prompt. That prompt matcher has been fixed in `ci-init.py`. A corrected run is still pending; the previous failed runs did not compile the kernel. The package workflow uploads APK artifacts only, not a flashable image. See [BUILD-PLAN.md](BUILD-PLAN.md) for the build sequence and safety gates.
