# Lavender — read-only phone preflight

This checklist collects the handset's current properties and partition-name references before any image is prepared. It is intentionally read-only. It does not unlock, flash, erase, format, mount, back up, restore or write any partition.

## From Windows PowerShell while Android is running

Connect the phone with USB debugging enabled. Run these commands one at a time:

```powershell
adb devices
adb shell getprop ro.product.device
adb shell getprop ro.product.model
adb shell getprop ro.product.vendor.model
adb shell getprop ro.build.version.release
adb shell getprop ro.build.version.sdk
adb shell getprop ro.vendor.build.version.release
adb shell getprop ro.vendor.build.fingerprint
adb shell getprop ro.boot.verifiedbootstate
adb shell getprop ro.boot.flash.locked
adb shell cat /proc/cmdline
adb shell cat /proc/partitions
adb shell ls -l /dev/block/bootdevice/by-name
```

The `ro.boot.*` properties are clues only. Custom ROMs can report values that do not reflect the bootloader's actual state. The `/proc/cmdline` output should be checked for the Shenchao panel marker already seen on this handset.

If a command returns `Permission denied` or the by-name directory is inaccessible, do not try to bypass Android security or run block-device commands from the normal Android shell. Use the OrangeFox recovery environment for read-only inspection instead.

## From OrangeFox recovery

Boot into OrangeFox using the phone's normal recovery key sequence. Do not select Install, Wipe, Format Data, Restore, Flash, or any option that writes a partition.

From the recovery terminal or an ADB shell connected to recovery, run only:

```sh
cat /proc/cmdline
cat /proc/partitions
ls -l /dev/block/bootdevice/by-name
ls -l /dev/block/by-name
```

Some paths may not exist in a given recovery build. That is not a reason to create them or change mounts.

## What to send back

Share the command output for product/model, Android/vendor version, verified-boot properties, `/proc/cmdline`, `/proc/partitions`, and the by-name symlink listing. Before sharing, remove any serial numbers, IMEI, MEID, phone numbers, Wi-Fi/Bluetooth MAC addresses, unique modem identifiers or other personal identifiers. Do not send a full unfiltered `getprop` dump.

If the by-name listing is denied in both Android and OrangeFox, report the exact permission error. Do not try `dd`, `su -c dd`, `fastboot flash`, `fastboot erase`, `fastboot boot`, `parted`, `sgdisk`, `fdisk`, `mkfs`, or any other command that reads raw partition contents or changes partition state as part of this checklist.

## Why this is needed

Community lavender recovery/device trees list boot, recovery, dtbo and vbmeta, plus sensitive persist and modem/EFS partitions. These are reference names only. We need the current handset's own listing before choosing a boot-image or recovery plan. A partition listing is not permission to write any of those partitions.