# Lavender port — build preparation plan

**Purpose:** prepare a reproducible plain-postmarketOS build for the Redmi Note 7 / Note 7S (`lavender`), before adding Cheip OS. This document is a host-side build plan only. It does not authorize flashing, partition writes, bootloader changes or firmware extraction.

## Current known target

- postmarketOS device package: `device-xiaomi-lavender`, package version `7-r2`.
- Panel package to select first: `device-xiaomi-lavender-kernel-shenchao`, version `7-r2`.
- Kernel package currently published by Nura: `linux-postmarketos-qcom-sdm660`, version `7.2.15-r2`; its module directory is `/usr/lib/modules/7.2.15-sdm660`.
- The published kernel package contains `/boot/vmlinuz`, `/boot/vmlinuz.efi` and the matching DTB `/boot/dtbs/qcom/sdm660-xiaomi-lavender-shenchao.dtb`, alongside BOE and Tianma DTBs.
- The phone's running Android kernel command line contains `mdss_dsi_nt36672a_shenchao_fhdplus_video`, so Shenchao is the evidence-based first panel target.
- The device package depends on the lavender firmware package, Adreno firmware, `mkbootimg`, `msm-firmware-loader` and SDM660 SoC / remoteproc packages. The lavender firmware package is proprietary; consume it through the supported package system and do not commit or redistribute blobs.

Package publication proves that the build inputs and matching DTB exist in the postmarketOS package ecosystem. It does **not** prove that a locally generated image has been built, that the phone boots it, or that all hardware functions.

## Host computer constraints

The host is currently Windows 11, with about 20 GB free and temporarily no internet access.

- pmbootstrap requires a Linux environment. Its current project documentation says WSL is unsupported and recommends VirtualBox instead. Use a native Linux host or a Linux virtual machine; do not plan this build around WSL/WSL2.
- pmbootstrap documentation recommends at least 2 GB RAM for compiling. Actual suitable VM memory depends on the PC's physical RAM; check this before configuring a VM.
- There is no reliable official minimum-disk figure in the sources reviewed. Twenty GB free is tight for a Linux VM, pmbootstrap work/cache, source extraction, kernel build output and a root filesystem image. Do not allocate the entire remaining disk blindly. Prefer additional free space or an external SSD; a practical planning target is 40–60 GB of workspace capacity, not a guaranteed minimum.
- Do not download or install the Linux VM while the PC is offline. No host-side build has been run yet.

## Build sequence once the PC has internet and sufficient storage

1. Prepare a supported Linux host (native Linux or VirtualBox VM). Confirm available RAM and disk before installing tools.
2. Obtain the current official pmbootstrap checkout and let pmbootstrap create/update its pmaports checkout. Use the current `main` source state at build time rather than relying on a stale mirror.
3. Run `pmbootstrap init` and select Nura's `edge` release channel, the `xiaomi-lavender` device and a minimal console UI. Nura's `edge` channel maps to the pmaports Git branch `main`, where the verified Shenchao and SDM660 packages are published. `edge` is rolling and may contain breaking updates; do not confuse the release-channel name `edge` with the Git branch name `main`. Avoid a graphical UI for first bring-up.
4. Select the `shenchao` kernel variant if prompted, then set it explicitly and confirm the state:

   ```sh
   pmbootstrap config kernel shenchao
   pmbootstrap status
   ```

   This device defines BOE, Shenchao and Tianma variants. Do not proceed unless the selected device is `xiaomi-lavender` and the selected kernel variant is `shenchao`.
5. Run `pmbootstrap deviceinfo_parse --kernel shenchao xiaomi-lavender` and inspect the resolved values. Confirm that the active DTB resolves to `qcom/sdm660-xiaomi-lavender-shenchao`, `append_dtb` and `generate_bootimg` are enabled, the flash method resolves to Fastboot, and the selected kernel package dependency is `linux-postmarketos-qcom-sdm660`. Record the vbmeta partition setting, but do not authorize a vbmeta write.
6. Build the SDM660 kernel and device package set through pmbootstrap. Confirm the resulting kernel release string, module tree, selected DTB and initramfs module list all agree with the recipe above. Verify that the built kernel config contains the NT36672A panel, Novatek touchscreen, MSM DRM, DPU/MDP5 and SPMI RRADC options. Do not treat a successful compile as proof of hardware function.
7. Build a plain console postmarketOS root filesystem / boot image only after the correct Shenchao variant is confirmed. Keep full-disk encryption disabled for the first laboratory image unless there is a clear reason to enable it.
8. Export the generated image artifacts to the host. Record checksums, pmbootstrap version, pmaports commit, kernel package version, device package version and build logs in a local notes file outside the public repository if logs could contain device identifiers.
9. Analyze the generated Android boot image offline. Compare its header version, page size, offsets, DTB placement, kernel and ramdisk layout with the handset's own stock boot image. Do not infer compatibility from the generic pmaports `deviceinfo` values alone.
10. Review the exact partition map, including boot, recovery, dtbo and vbmeta, plus Fastboot behavior and a tested restore path. Reference Android trees list these partitions, but the live phone must be checked read-only. The reference deviceinfo uses a Fastboot flash method and generates a boot image; that is not proof that this handset supports fastboot boot.
11. Only after all checks above, consider a one-time test boot or a flash plan. Any phone write needs a separate explicit approval after backup and recovery review.

## Current upstream recipe verification — 2026-12-09

The live Nura pmaports `main` recipe has now been checked directly in the public source mirror. This supersedes the older, incomplete recipe excerpts:

- `device/testing/device-xiaomi-lavender/APKBUILD` is version `7-r2` and creates three kernel subpackages: `kernel-boe`, `kernel-shenchao`, and `kernel-tianma`. Each kernel subpackage depends on `linux-postmarketos-qcom-sdm660`.
- The deviceinfo defines three explicit DTB variants: `qcom/sdm660-xiaomi-lavender-boe`, `qcom/sdm660-xiaomi-lavender-shenchao`, and `qcom/sdm660-xiaomi-lavender-tianma`. It sets `deviceinfo_append_dtb="true"`, `deviceinfo_generate_bootimg="true"`, `deviceinfo_generate_extlinux_config="true"`, `deviceinfo_flash_sparse="true"`, `deviceinfo_flash_kernel_on_update="true"`, and `deviceinfo_flash_method="fastboot"`.
- The boot-image recipe values in that deviceinfo are base `0x00000000`, kernel offset `0x00008000`, ramdisk offset `0x01000000`, second offset `0x00f00000`, tags offset `0x00000100`, and page size `4096`. These are the current pmaports generator inputs; they are **not** proof that the resulting image is compatible with this handset's currently installed boot chain.
- The recipe sets `deviceinfo_flash_fastboot_partition_vbmeta="vbmeta"`. Nura's deviceinfo reference defines this as the AVB partition to receive a custom vbmeta image with the verity flag disabled. Treat this as a potentially consequential write path, not a harmless setting; see the dedicated vbmeta safety section below.
- `kernel-cmdline.conf` contains `msm.prefer_mdp5=false`. The Shenchao and Tianma initramfs module lists are identical: `msm`, `novatek-nvt-ts`, `panel-novatek-nt36672a`, `pmi8998_fg`, `qcom_smbx`, and `qcom-spmi-rradc`.
- The current SDM660 kernel APKBUILD is version `7.2.15-r2`, builds tag `v7.2.15-sdm660` with LLVM/Clang, and packages `/boot/vmlinuz`, `/boot/vmlinuz.efi`, modules and Qualcomm DTBs. The device package's `mkbootimg` dependency and `deviceinfo_generate_bootimg` setting establish the intended Android boot-image generation route.
- The matching packaged kernel config explicitly enables `CONFIG_DRM_MSM=m`, `CONFIG_DRM_MSM_MDP5=y`, `CONFIG_DRM_MSM_DPU=y`, `CONFIG_DRM_MSM_DSI=y`, `CONFIG_DRM_PANEL_NOVATEK_NT36672A=m`, and `CONFIG_TOUCHSCREEN_NOVATEK_NVT_TS=m`. It also has `CONFIG_QCOM_SPMI_RRADC=m`. This is stronger evidence than merely finding driver source files: the published kernel build configuration selects the relevant display and touch modules. It still does not prove the modules load or that the display works on the handset.
- The `msm.prefer_mdp5=false` kernel argument and enabled MDP5/DPU config should be kept together as upstream specifies; do not remove or rewrite the command-line setting without testing.

Source files:
- APKBUILD: https://github.com/external-mirrors/pmaports/blob/main/device/testing/device-xiaomi-lavender/APKBUILD
- deviceinfo: https://github.com/external-mirrors/pmaports/blob/main/device/testing/device-xiaomi-lavender/deviceinfo
- Shenchao initramfs modules: https://github.com/external-mirrors/pmaports/blob/main/device/testing/device-xiaomi-lavender/modules-initfs.shenchao
- kernel command line: https://github.com/external-mirrors/pmaports/blob/main/device/testing/device-xiaomi-lavender/kernel-cmdline.conf
- SDM660 kernel APKBUILD: https://github.com/external-mirrors/pmaports/blob/main/device/testing/linux-postmarketos-qcom-sdm660/APKBUILD
- SDM660 kernel config: https://github.com/external-mirrors/pmaports/blob/main/device/testing/linux-postmarketos-qcom-sdm660/config-postmarketos-qcom-sdm660.aarch64

## Important kernel-version note

Nura's current published SDM660 package is `7.2.15-r2`. Newer upstream Linux 7.3 stable releases exist, while the currently published SDM660-specific package remains at 7.2.15-r2. For the first device bring-up, do not arbitrarily replace the known SDM660 package with generic 7.3 sources: first verify that the SDM660-specific kernel tree, panel drivers, DTBs and pmaports recipe have a compatible maintained update. A newer generic kernel version is not automatically a drop-in replacement for this device port.

## Unofficial prebuilt archive found — do not flash

A third-party SourceForge project named `lavender postmarketos builds` lists Plasma Mobile and Plasma Desktop recovery ZIPs for lavender, posted 2026-11-07. The project page shows no source commits, provides only vague recovery-flashing instructions, and lists a password for the archives. The Plasma Mobile download page publishes a SHA-256 digest and says it was malware-scanned, but neither item proves who built it, what source revision it contains, whether it selects the Shenchao DTB, or whether its installer is safe for this phone.

**Decision:** do not use these ZIPs as the first boot image or flash them through OrangeFox. Treat them as untrusted until the source tree, build recipe, archive contents, installer script and hardware variant can be independently audited. The project is a lead for further research only, not a replacement for our reproducible build.

## Verified-boot / vbmeta handling

Nura's current deviceinfo reference explains that `deviceinfo_flash_fastboot_partition_vbmeta` identifies the AVB partition to receive a custom `vbmeta.img` with the verity flag disabled. pmbootstrap exposes a separate `flasher flash_vbmeta` action. Therefore the lavender recipe's `vbmeta` value is not just descriptive metadata: it identifies a potentially consequential write path.

**Do not run `pmbootstrap flasher flash_vbmeta` for this phone as part of initial bring-up.** First establish the handset's actual AVB state, current vbmeta contents/chain, bootloader acceptance rules, and whether the port genuinely needs modified vbmeta. A community LineageOS BoardConfig that enables AVB and a generic pmaports deviceinfo setting do not prove that writing the generated vbmeta image is necessary or safe for this particular installation.

pmbootstrap also documents `pmbootstrap flasher boot` as a temporary boot action, but the existence of that command does not prove that this handset's Fastboot implementation supports it. Any future temporary-boot attempt still requires a compatible boot image, a working Fastboot connection and a verified recovery plan.

## Stock boot-image and ROM-region investigation

The supplied Android report previously showed a vendor fingerprint resembling `MIUI 12.5.3.0.QFGMIXM`, which corresponds to a Global Android 10 Redmi Note 7 firmware build. AOSP's boot-image documentation says Android 10 uses boot image header version 2. This is a useful expectation to check, **not a substitute for inspecting the actual boot image**: the phone currently runs a custom ROM, and its current boot/recovery images may not match the old vendor fingerprint.

Use pmbootstrap's supported analyzer on a locally obtained copy of the relevant boot image:

```sh
pmbootstrap bootimg_analyze /path/to/boot.img
```

The analyzer also supports recovery images. Record the reported header version, page size, kernel/ramdisk sizes, command line and DTB handling. Keep the image and analysis output private/off-repository if they contain device identifiers.

There is also a regional firmware mismatch to resolve before choosing a stock restore package. The phone was sold as a Redmi Note 7S in India, where firmware listings show a separate India `QFGINXM` build; the reported `QFGMIXM` string is Global. Do not download or restore a Global ROM solely because that vendor property appears in the report. Verify the handset's current full build string and original sales region first. Neither fingerprint string nor region has been independently verified from the bootloader or original packaging.


The handset family launched with Android 9 (Pie), while the supplied report shows a later MIUI 12.5 Android 10 vendor base. AOSP documents different boot-header requirements for Android 9 and Android 10, but the report is from a custom ROM and does not establish which exact boot image the device is currently using. Do not choose header v1 or v2 based on the launch version or vendor fingerprint alone; inspect the actual stock and current boot/recovery images with `pmbootstrap bootimg_analyze` before selecting the generated header version.

## Partition and boot-chain reference cross-check

Two public Android device trees for lavender provide additional reference data, but neither is a live partition dump from this handset:

- The TeamWin TWRP android-9.0 device tree's recovery.fstab lists boot, recovery, dtbo, and vbmeta, as well as persist, modemst1, modemst2, fsc, and fsg. Treat the EFS/modem/persist partitions as especially sensitive; never overwrite them as part of a test.
- The same TWRP BoardConfig.mk specifies 64 MiB boot and recovery partition sizes, a 4096-byte page size, base address 0x00000000, tags offset 0x00000100, and ramdisk offset 0x01000000. These are Android recovery build settings from that source branch, not verified live values or proof that a new Linux image fits.
- The LineageOS lineage-20 lavender BoardConfig.mk sets BOARD_KERNEL_SEPARATED_DTBO := true, declares an 8 MiB DTBO image partition, and enables AVB. This reinforces that DTBO and verified-boot handling must be considered. Other recovery builds may configure AVB differently; do not assume AVB is disabled or enabled from a single community build configuration.

Before any image installation, compare these references with the actual device's read-only Fastboot variables and partition metadata, and inspect the stock boot.img and dtbo.img. The reference trees help identify what to inspect; they do not authorize writing any partition.

## Explicit blockers

- The current Nura pmaports `main` recipe has been checked in the public source mirror. Before a local build, compare the exact checked-out pmaports commit with the documented recipe version and re-check that the package versions and config have not changed.
- The Shenchao variant selection is documented by pmbootstrap; it still needs to be confirmed in the actual local `pmbootstrap init` output and resolved deviceinfo before building.
- Stock ROM `boot.img` header/version and its partition metadata have not been inspected.
- The user has confirmed the bootloader is unlocked and the phone enters bootloader Fastboot mode (not FastbootD). Do not repeat basic codename/unlock/mode checks.
- The user has already run the read-only Fastboot checks successfully, confirming host-to-bootloader communication, unlocked status and bootloader Fastboot mode (not FastbootD). `fastboot boot` support remains unverified.
- Exact flash partition and a reliable recovery/restore procedure remain unverified.
- No local build or device boot test has been performed.

TeamWin lavender recovery fstab: https://github.com/TeamWin/android_device_xiaomi_lavender/blob/android-9.0/recovery.fstab
TeamWin lavender recovery BoardConfig: https://github.com/TeamWin/android_device_xiaomi_lavender/blob/android-9.0/BoardConfig.mk
LineageOS lavender BoardConfig (AVB and separate DTBO reference): https://github.com/LineageOS/android_device_xiaomi_lavender/blob/lineage-20/BoardConfig.mk
Nura deviceinfo reference (vbmeta semantics): https://docs.nura.eco/pmaports/main/packaging/device-packages/deviceinfo-reference.html
pmbootstrap command documentation (bootimg_analyze, flasher boot and flash_vbmeta): https://docs.nura.eco/pmbootstrap/main/usage.html
AOSP boot image header versions: https://source.android.com/docs/core/architecture/bootloader/boot-image-header
Redmi Note 7 / 7S regional firmware reference: https://xmfirmwareupdater.com/miui/lavender/
pmbootstrap multi-kernel selection source: https://gitlab.com/postmarketOS/pmbootstrap/-/blob/bd4a7d5d3f2c6fcdc7d42abeee1fd69d505db835/pmb/config/init.py
Kernel source branch: https://github.com/sdm660-mainline/linux/tree/qcom-sdm660-7.2.15
Shenchao DTS: https://github.com/sdm660-mainline/linux/blob/qcom-sdm660-7.2.15/arch/arm64/boot/dts/qcom/sdm660-xiaomi-lavender-shenchao.dts
SDM660 defconfig: https://github.com/sdm660-mainline/linux/blob/qcom-sdm660-7.2.15/arch/arm64/configs/sdm660_defconfig
NT36672A panel Makefile: https://github.com/sdm660-mainline/linux/blob/qcom-sdm660-7.2.15/drivers/gpu/drm/panel/Makefile
Novatek touchscreen driver: https://github.com/sdm660-mainline/linux/blob/qcom-sdm660-7.2.15/drivers/input/touchscreen/novatek-nvt-ts.c
SourceForge project listing: https://sourceforge.net/projects/lavender-postmarketos-builds/

## Prohibited until separately reviewed and approved

Do not run `fastboot flash`, `fastboot erase`, `dd` writes, bootloader unlock commands, format commands, or recovery restore commands as part of this build preparation. Do not put proprietary firmware, stock images, partition dumps, private keys or raw logs containing identifiers into this repository.


## Live handset read-only report — 2026-12-09

A Windows ADB report was received from the target handset. The raw report is kept outside this repository because its kernel command line contains device-unique identifiers. Sanitized findings:

- ADB identifies the device as `lavender`, model `Redmi Note 7`; board/SoC properties report `sdm660` / `SDM660`; CPU ABI is `arm64-v8a`.
- The running kernel reports `4.19.325-cip136-st20-SouthWest-NG-0.23.0-dynamic`. This is the installed Android kernel, not the postmarketOS kernel.
- The kernel command line contains `mdss_mdp.panel=1:dsi:0:qcom,mdss_dsi_nt36672a_shenchao_fhdplus_video:config0:1:none:cfg:single_dsi`, independently reinforcing the Shenchao NT36672A panel selection. It also contains `androidboot.dtbo_idx=7`; this is a boot-time selected DTBO index, not proof that the postmarketOS DTB should be selected by index 7. Keep the upstream Shenchao DTB choice based on panel evidence and inspect the actual DTBO only through a safe image-analysis workflow.
- The live by-name listing exposes `boot`, `recovery`, `dtbo`, `dtbobak`, `vbmeta`, `vbmetabak`, `persist`, `persistbak`, `modemst1`, `modemst2`, `fsc`, and `fsg`, among other partitions. The `boot` and `recovery` names resolve to single partition nodes, and no `boot_a`/`boot_b` or slot suffix was reported. This supports a non-A/B layout. The report does not reveal partition sizes or contents.
- The mount table shows `/system`, `/vendor`, `/product`, and `/odm` mounted through device-mapper logical devices, with `/metadata`, `/cache`, `/persist`, firmware and userdata on physical eMMC partitions. `ro.boot.dynamic_partitions=true` and `ro.boot.super_partition=system` are reported, but the by-name listing does not show a conventional `super` partition. Do not infer the exact dynamic-partition metadata layout from these properties alone.
- Android system release/sdk properties say 17/37, while system and vendor fingerprints identify an Android 10-era `QFGMIXM` build and vendor API level is 28. This is internally inconsistent and likely reflects custom-ROM property behavior or inherited vendor identifiers. Do not use these values alone to choose a stock ROM, boot header, or firmware region.
- Verified-boot properties conflict: `getprop` reports `green`, `ro.boot.flash.locked=1`, and `vbmeta.device_state=locked`, while the raw kernel command line contains `androidboot.verifiedbootstate=orange`. AOSP documents orange as the unlocked boot state and green as locked with OEM-key verification. The user has subsequently confirmed directly that the bootloader is unlocked and the handset enters bootloader Fastboot mode (not FastbootD). Treat that direct confirmation as current; the contradictory Android-side properties are unreliable/inherited reporting and do not override it.
- The command line reports India-related hardware configuration text (`androidboot.hwc=India_48_5`) and hardware version `1.79.0`. This is consistent with the user's India retail description but is not enough to select a firmware package.
- `/proc/partitions` and framebuffer sysfs reads were denied, and `/proc/bootconfig` was absent. Do not bypass these access limits or root the phone for this investigation.

### Updated next checks

1. Do not attempt flashing, temporary boot, vbmeta writes, unlocking or relocking based on this report.
2. The user has confirmed unlocked bootloader and bootloader Fastboot mode. Do not repeat these checks. The ADB `getprop` green/locked values conflict with that direct confirmation and should be treated as unreliable Android-side reporting. PC-to-Fastboot USB command communication and `fastboot boot` support remain separate, unverified questions.
3. Obtain the exact current custom-ROM build identity from Android Settings/About phone or the ROM's own build information; treat inherited fingerprint values as clues only.
4. Select a regional stock Fastboot ROM only after confirming the exact model/region from trustworthy evidence. Do not restore or flash it as part of this check.
5. Preserve `persist`, `persistbak`, `modemst1`, `modemst2`, `fsc`, `fsg`, `vbmeta`, and `vbmetabak`. The listing identifies their names only; no backup has been made.



## Fastboot status update — 2026-12-09

The user has confirmed directly that the bootloader is unlocked and the phone boots into the bootloader's Fastboot mode, not Android userspace FastbootD. This supersedes the earlier plan to establish unlock state through additional `getvar` checks. The Android ADB report's `green` / `locked` properties conflict with the direct confirmation and should be treated as unreliable or inherited Android-side values, not as a reason to re-check the already-confirmed state.

Still not established: whether this bootloader supports `fastboot boot`, and whether the generated postmarketOS boot image matches the device's boot-image header, DTB/DTBO and AVB requirements. Host-to-bootloader Fastboot communication has been confirmed by the user's successful read-only checks. No flash, erase, vbmeta write or temporary boot has been attempted or authorized.


## Remote build attempt and CI correction — 2026-12-10

The fork contains a GitHub Actions workflow at `.github/workflows/lavender-kernel-build.yml`. It runs on an Ubuntu hosted runner and is intended to build the Nura SDM660 kernel package plus the lavender Shenchao device packages, then upload APK packages and checksums as a build artifact. It explicitly does not flash or communicate with the handset. This is a package-build stage, not yet a flashable postmarketOS image or a Cheip OS release image.

The first CI attempts reached the `pmbootstrap init` step but timed out at the initial work-directory prompt. The CI log showed pmbootstrap printing the prompt's closing bracket and colon on separate lines, while `ci-init.py` expected them to be adjacent. The prompt matcher was corrected on 2026-12-10 to allow whitespace/newlines between `]` and `:`. No kernel compilation occurred in those failed attempts. The corrected workflow has not yet been observed running successfully; a new workflow run must be started from GitHub Actions if the push-triggered run is not created automatically.

After a successful package build, inspect the artifact contents, kernel release/config, DTB selection, Shenchao module list and checksums. Only then proceed to building a plain console postmarketOS rootfs/boot image. Do not call the APK artifact flashable, and do not flash or temporary-boot anything without separate image-format and recovery review.
