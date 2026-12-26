# PBRP Device Tree - Xiaomi Redmi Note 13 Pro+ 5G (`zircon` / `mt6886`)

PitchBlack Recovery Project (PBRP) device tree for **Redmi Note 13 Pro+ 5G** (`zircon`, `23090RA98G`).

**Maintainer:** NixzKyu  
**Build target:** `pb_zircon-eng` (`android-12.1` PBRP manifest)

## Device Specs (relevant to recovery)

| Property | Value |
|---|---|
| Device | Redmi Note 13 Pro+ 5G (`zircon`) |
| SoC | MediaTek MT6886 |
| Display | 1220x2712, 120Hz |
| A/B | Virtual A/B (`launch_with_vendor_ramdisk`) |
| Boot image | `vendor_boot` v4 (recovery in vendor_boot, no separate recovery/kernel image) |
| Partitions | Dynamic partitions / super (`erofs` logical partitions) |
| Encryption | FBEv2 (`aes-256-xts:aes-256-cts:v2+inlinecrypt_optimized`), metadata decrypt, KeyMint 2.0 (MITEE) |

## Build

### Manual (PBRP manifest)

```bash
repo init -u https://github.com/PitchBlackRecoveryProject/manifest_pb -b android-12.1
repo sync -c --no-tags --no-clone-bundle -j4

# place this tree at: device/xiaomi/zircon
source build/envsetup.sh
lunch pb_zircon-eng
mka vendorbootimage
```

> Catatan: zircon adalah device recovery `vendor_boot` (tanpa partisi recovery terpisah), jadi target build yang dipakai adalah `vendorbootimage`.

### GitHub Actions

Workflow **Build PBRP for zircon** (`.github/workflows/build_pbrp.yml`) builds with manifest PBRP `android-12.1`.

Output: `out/target/product/zircon/vendor_boot.img`

## Flash (bootloader)

```sh
fastboot flash vendor_boot_a vendor_boot.img
fastboot flash vendor_boot_b vendor_boot.img
fastboot reboot recovery
```

## Credits

- **NixzKyu** (<arkhan.nixstudios@gmail.com>) - Maintainer & PBRP zircon device tree.
- [PitchBlack Recovery Project](https://github.com/PitchBlackRecoveryProject)
- [TeamWin Recovery Project](https://github.com/TeamWin) and upstream contributors.

## Notes

- This tree is intended for `zircon` (MT6886). Do **not** flash on other devices.
- Recovery images modify boot/vendor_boot partitions; use at your own risk and keep a known-good backup.
