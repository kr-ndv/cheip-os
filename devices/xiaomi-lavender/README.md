# Xiaomi Redmi Note 7S / Redmi Note 7 (`lavender`) — Cheip OS port

**Port status: `port` — research and preparation only.**  
**Maintainer:** `kr-ndv`  
**Hardware testing:** not started  
**Cheip OS boot test:** not performed

## Target

- Retail target: Xiaomi Redmi Note 7S (India)
- Device codename used by the Linux device support: `lavender`
- postmarketOS device package: `device-xiaomi-lavender`
- SoC family: Qualcomm Snapdragon 660 / SDM660
- CPU architecture: `aarch64`
- GPU family: Qualcomm Adreno 512

The Redmi Note 7S is being targeted through the existing `lavender` device support. Before choosing a panel-specific kernel package or producing an install image, confirm the exact model/build and display-panel variant on the actual handset.

## Existing Linux support found during initial research

- postmarketOS publishes a `device-xiaomi-lavender` package.
- Separate device packages exist for BOE, Shenchao and Tianma display variants.
- A postmarketOS kernel package named `linux-postmarketos-qcom-sdm660` is published.
- Recent upstream DRM panel-driver work (October 2026) adds explicit Novatek NT36672A panel support for the Shenchao and Tianma panels used in `lavender`; the exact Shenchao panel model string is still unknown.

- The upstream Linux kernel source tree contains `sdm660-xiaomi-lavender.dts`.

These are evidence that a Linux porting base exists; they do **not** prove that every hardware function works on this particular Redmi Note 7S, nor that Cheip OS has booted on it. The panel driver work and package variants must be matched to the handset's actual panel; do not select one by guesswork.

## Bring-up status

No subsystem is marked as working until it is tested on this handset.

| Subsystem | Status |
|---|---|
| Boot chain / postmarketOS boot | Not tested |
| Display and backlight | Not tested |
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

## Safety and repository boundaries

- Keep all device-specific Cheip OS changes inside this directory.
- Do not add proprietary firmware blobs or private keys to Git.
- Keep stock images, partition dumps, logs that may contain identifiers, and other device captures outside the repository.
- Do not flash, erase, format, or write to phone partitions until the exact model, boot path, backups and recovery route have been checked and the user has approved the operation.
- Do not claim a subsystem is working, set a `tested` release version, or mark this port ready without real device testing.
- Cheip OS's shared packages, release signing key, installer and OTA infrastructure remain outside this device port. The current OTA guide also notes that device-kernel build/sign integration is not yet complete.

## Next steps

1. Confirm the handset's exact model number, current software build and display-panel variant.
2. Confirm the bootloader state and the supported postmarketOS boot method without writing to the device.
3. Complete personal-data and stock-firmware backup planning before any unlock operation.
4. Prepare a clean Linux/postmarketOS bring-up using the existing `lavender` device and SDM660 kernel support.
5. Boot plain postmarketOS first; only then bring up and test hardware in the order specified in `docs/PORTING.md`.
6. Integrate Cheip OS only after the postmarketOS base is stable.

## Research references

- [postmarketOS device package: device-xiaomi-lavender](https://pkgs.nura.eco/package/main/postmarketos/aarch64/device-xiaomi-lavender)
- [postmarketOS SDM660 kernel package](https://pkgs.nura.eco/package/main/postmarketos/aarch64/linux-postmarketos-qcom-sdm660)
- [Upstream Linux device tree: sdm660-xiaomi-lavender.dts](https://linux.googlesource.com/linux/kernel/git/torvalds/linux/+/refs/heads/master/arch/arm64/boot/dts/qcom/sdm660-xiaomi-lavender.dts)
- [Upstream DRM panel-driver work for Shenchao and Tianma NT36672A panels (October 2026)](https://repo.or.cz/drm/drm-tip.git/commit/8258a37702b9b9cf27f5c0ea07625e3e6bd74f5a)
- [postmarketOS lavender hardware enablement history](https://gitlab.com/postmarketOS/pmaports/-/merge_requests/4897)
- [LineageOS device information for lavender](https://lineageos.github.io/lineage_wiki/devices/lavender/)

This README is a research log, not an installation guide. Commands and flashing instructions will be added only after they are verified for the actual handset.
