# Status

Last updated: 2026-11-28 · state: **bring-up, not boot-verified**

## Component matrix

| Component | State | Blocker |
|---|---|---|
| Board config, partitions, fstab | ✅ done | — |
| Vendor blob pipeline | ✅ done | — |
| `boot` / `init_boot` / `vendor_boot` | ✅ stock | Kept from the shipping firmware |
| Kernel from published sources | ⚠️ conditional | Published 6.6.89 vs shipping 6.6.118 modules |
| SELinux | ⚠️ permissive skeleton | Per-daemon policy not written |
| Display / SurfaceFlinger | ⚠️ untested | `vendor.mediatek.hardware.composer_ext`, PQ configuration |
| Touch | ⚠️ untested | `vendor.oplus.hardware.touch-V2-service`, `odm/firmware/tp` |
| Audio | ⚠️ untested | AIDL `android.hardware.audio.core` v2 |
| Wi-Fi | ⚠️ untested | `wlan_drv_gen4m_6899.ko` must match the running kernel |
| Bluetooth | ⚠️ untested | `bluetooth.ko` in `vendor_dlkm` |
| Telephony / RIL | ⚠️ untested | `mtkfusionrild`, vendor RIL properties |
| Charging | ⚠️ untested | `vendor.oplus.hardware.charger-V10-service` |
| Camera | ❌ not working | Proprietary MTK camera stack; `odm/etc/camera` (857 MiB) tuning database |
| Fingerprint / face | ❌ not working | `vendor.oplus.hardware.biometrics.*` |
| NFC | ⚠️ untested | `android.hardware.nfc-service-tms` |

Legend: ✅ complete · ⚠️ untested or partially working · ❌ known broken.

## How to verify a component

```bash
# HAL registered and alive?
adb shell service list | grep -i <name>
adb shell dumpsys <service>

# Policy denials (the most common bring-up failure)
adb shell dmesg | grep 'avc:'
adb logcat -b all | grep 'avc:'

# Which modules are actually loaded
adb shell lsmod
adb shell cat /vendor/lib/modules/modules.load
```

## Roadmap

1. First boot with the stock boot chain and a self-built `super`.
2. Replace the permissive domain with per-service policy, driven by `avc: denied` reports.
3. Bring up display, touch and audio.
4. Rebuild kernel and `vendor_dlkm` as a matched pair from the published sources.
5. Investigate camera and biometrics.
