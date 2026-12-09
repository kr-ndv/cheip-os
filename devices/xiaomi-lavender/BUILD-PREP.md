# Lavender postmarketOS build preparation

**Scope: host-side preparation only. No phone partitions are written by any command in this guide.**

The first goal is a plain postmarketOS console image for the Redmi Note 7 / Note 7S (`xiaomi-lavender`), using the Shenchao panel variant. Cheip OS must not be added until this base image has booted and its hardware has been checked.

## Verified upstream starting point

- Device package: `device-xiaomi-lavender`, current Nura main package version `7-r2`.
- Panel variant: `device-xiaomi-lavender-kernel-shenchao`, package version `7-r2`.
- Kernel: `linux-postmarketos-qcom-sdm660`, current Nura main package version `7.2.15-r2`.
- The published kernel package contains `/boot/vmlinuz`, `/boot/vmlinuz.efi`, and the lavender BOE, Shenchao and Tianma DTBs.
- The Shenchao subpackage selects `qcom/sdm660-xiaomi-lavender-shenchao` and its early-boot module list includes `msm`, `novatek-nvt-ts`, `panel-novatek-nt36672a`, `pmi8998_fg`, `qcom_smbx` and `qcom-spmi-rradc`.

These are package and source facts, not a claim that the phone has booted Linux successfully.

## Host requirements

pmbootstrap is intended to run on a Linux host. Its current documentation says operating systems other than Linux are unsupported and recommends a Linux virtual machine when the PC does not run Linux. WSL is not officially supported.

This PC currently runs Windows 11 and has about 20 GB free, with internet access temporarily unavailable. Do not start downloading or building until connectivity is restored. 20 GB should be treated as potentially tight for a Linux VM, pmbootstrap work data, source trees and build caches; measure the actual free space and allocate a separate, adequately sized virtual disk or Linux volume first. pmbootstrap's `-w` option can set the work directory used for chroots, caches and built packages.

## First host-side session

After the Linux environment has internet access:

1. Install current pmbootstrap using the official installation instructions: https://docs.nura.eco/pmbootstrap/main/installation.html
2. Clone or update this Cheip OS fork and check out branch `port/redmi-note-7s-lavender`.
3. Run `pmbootstrap init` and select the Nura `main` channel, device `xiaomi-lavender`, and a plain console UI. If the kernel variant is requested, select `shenchao`. The `main` channel is chosen because the verified Shenchao device and SDM660 kernel packages are published there; it is a rolling development channel, not a stable release.
4. Set the kernel variant explicitly and verify it:

   ```sh
   pmbootstrap config kernel shenchao
   pmbootstrap status
   ```

   Confirm the device is `xiaomi-lavender` and the kernel variant is `shenchao` before building.
5. Ask pmbootstrap to parse the Shenchao-specific device metadata:

   ```sh
   pmbootstrap deviceinfo_parse --kernel shenchao xiaomi-lavender
   ```

   The parsed output should resolve the Shenchao DTB, Fastboot method and boot-image-generation settings. Stop and investigate if it selects another panel or omits the Shenchao-specific deviceinfo.
6. Build the plain installation image without specifying a physical disk:

   ```sh
   pmbootstrap install
   pmbootstrap export
   ```

   Do not use `--disk` or `--sdcard`; those options write to a block device. Do not run any `pmbootstrap flasher` command during this build-preparation stage.
7. Locate the exported boot image and inspect it with:

   ```sh
   pmbootstrap bootimg_analyze /path/to/exported/boot.img
   ```

   Preserve the exported image and build log outside the Git repository. Do not commit images, firmware blobs, raw partition dumps or private device logs.
8. Obtain a matching stock boot image from the exact firmware currently present on the phone, if it can be identified reliably. Inspect it with the same `pmbootstrap bootimg_analyze` command and compare header version, page size, load offsets, DTB placement, ramdisk layout and command line with the generated postmarketOS image.

## Mandatory gates before any device boot

The reference deviceinfo snapshot uses Android/Fastboot image generation, DTB append, 4096-byte page size and legacy load-offset fields. Those values are a useful source reference, but they are not a substitute for inspecting this handset's stock boot image.

Do not try `fastboot boot` or flash any partition until all of the following are known:

- the exact boot header format accepted by this handset's bootloader;
- whether its bootloader supports temporary boot from RAM;
- the exact boot, vbmeta and rootfs target partitions required by the selected install method;
- whether the generated image matches the stock boot image format and deviceinfo parameters;
- the exact stock firmware package needed for recovery and a complete, off-device backup plan;
- a working recovery path through the installed custom recovery or verified Fastboot procedure.

A Fastboot-oriented deviceinfo does not prove `fastboot boot` is supported. A user-reported unlocked bootloader does not prove a generated image is compatible.

## Build outcome

A successful host build only means the image was generated. The milestone is reached only after the phone boots plain postmarketOS and the display, touch, USB networking and core hardware are tested on this exact handset. Cheip OS integration follows that milestone, not before.
