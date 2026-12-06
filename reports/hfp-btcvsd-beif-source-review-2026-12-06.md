# MT6897 HFP source review — 2026-12-06

Read-only source analysis. No device changes or kernel replacements. Downloaded reference files: `C:/Users/GY/Documents/GitHub/temp/hfp-source-20261206/`.

## Pinned official source

OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_mt6897 branch `oneplus/mt6897_b_16.0.0_oneplus_pad`, commit `76792af3e1fefabd34be6dd684bfc9facc4d5b17` (GitHub tree response was not truncated).

Relevant files under `kernel/kernel_device_modules-6.1/`:
- `sound/soc/mediatek/common/mtk-btcvsd.c`
- `sound/soc/mediatek/mt6897/mt6897-dai-hostless.c`
- `sound/soc/mediatek/mt6897/mt6897-dai-pcm.c`
- `arch/arm64/boot/dts/mediatek/mt6897.dts`

BEIF: `vendor/mediatek/kernel_modules/connectivity/bt/mt66xx/btif/btmtk_beif.c`.

## Findings

1. buntOS patch 0086 registers `H4_RECV_SCO` with `hci_recv_frame`. `btmtkbeif_send_frame()` prepends the H4 packet type and sends all accepted frames through `btmtkbeif_tx`; its `HCI_SCODATA_PKT` case increments a counter. These are real transport entry points, but neither proves that firmware selects HCI instead of the separate BTCVSD SRAM route. BEIF is a shared-memory HCI transport, not itself the audio decoder or speaker route.
2. Patch 0163 explicitly limits its initial scope to speaker/microphone AFE, ETDM4 and ADDA. Its machine driver uses 48 kHz / four 32-bit slots. It is not an HFP Client implementation and cannot be copied as a Bluetooth-call fix. Its shared register map is useful evidence, not proof of Lenovo/OnePlus binary compatibility.
3. Official `mtk_pcm_btcvsd_prepare()` calls `mtk_btcvsd_snd_set_state(..., RUNNING)`. That function enables Linux IRQ plus the hardware IRQ mask when either direction is non-IDLE, and disables them when both are IDLE. `mtk_pcm_btcvsd_trigger(START/RESUME)` separately sets `trigger_start=1`. `STOP/SUSPEND` clears it and sets ENDING; close sets IDLE. Merely opening the node or issuing `BT_SCO=on` does not establish these steps happened.
4. The BTCVSD IRQ handler first rejects `bypass_bt_access`, then rejects both streams being inactive, then requires control bit31 and packet type less than `BT_SCO_CVSD_MAX`. RX/TX then move data through the BT SRAM address registers and packet buffers. TX additionally checks `trigger_start`. The driver exposes `BTCVSD Band` (NB/WB), Bypass, Tx Mute, IRQ-received and Timeout controls. Bypass=1 skips packet handling; it is not an enable switch. Band only sets an enum; it does not bring up a call by itself.
5. BTCVSD is not ordinary decoded PCM despite its ALSA S16_LE facade. RX structures use 30-byte data pieces plus two validity bytes; TX uses 60-byte pieces; the driver contains mSBC silence frames and no full speech decode stage. Playback buffer size must be divisible by TX packet size. A bridge needs the vendor codec/packet handling (or an equivalent decoder), not a blind PCM85-to-speaker copy.
6. `Hostless BT DAI` declares playback/capture, but its explicit BT DL route is to `I2SOUT6`. It is distinct from the BTCVSD packet device. `Hostless Speech` has modem PCM-to-ADDA/I2S routes. Opening PCM37/85 interchangeably is not a sufficient routing experiment; the board's amplifier path must also be connected.
7. Official DT maps BTCVSD PKV registers at 0x18830000, SRAM at 0x18840000, and GIC SPI897. Earlier Lenovo live interrupt was GIC929 / Linux IRQ556. **Correction: these hardware interrupt numbers agree: SPI897 corresponds to GIC INTID929 (897 + 32).** Linux IRQ556 is dynamically assigned and is another namespace. This review has not obtained the exact Lenovo kernel source or proved its implementation identical. Prior live HAL symbols/mixer/IRQ naming establish analogous code exists, not identical code.

## Minimal next repair plan

Retain the current kernel/vendor. First correlate actual Lenovo controls and DT with the official lifecycle above. During a call, trace the existing HAL's `BT_SCO_RX_Begin/TX_Begin`, PCM prepare/trigger, IRQ mask and ISR conditions. Confirm which gate blocks data, including Bypass, Band, timeout and packet-valid state. Do not force register values from OnePlus DT.

If the driver never prepares/starts: add a bounded userspace HFP adapter invoking the existing Lenovo BTCVSD stream path with matching packet buffers, WB codec state and clean teardown. If it does start but IRQ/valid packets never arrive: trace controller routing and BEIF receive dispatch, before writing a speaker bridge. If packets arrive, reuse Lenovo's codec layer to decode to PCM, then route to normal speaker and microphone streams. HFP HF versus AG is not explicitly tested in these driver functions; this supports role-independent packet handling as a hypothesis, not proof of a working HF product path.

The previous live `BT_SCO=on` trial did not open BTCVSD descriptors or advance IRQ counts. The official source makes that result consistent with missing stream activation; it does not establish hardware failure or kernel incapability. A replacement kernel is not justified by this evidence.

## Supplemental DT, codec and startup review

Downloaded and inspected patch 0085, mainline `mt6897.dtsi`, `mt6897-lenovo-tb375fc.dts`, patch 0162 and `bsp/lenovo-tb375fc/mkosi.extra/usr/libexec/buntos/sound-up` from the user-provided repository.

- Bluetooth DT describes BGF at 0x18800000, CONN at 0x18000000, SW and bus-hang interrupts SPI614 and SPI891, plus a `mediatek,connsys` dependency. These are HCI transport resources, distinct from the BTCVSD packet/IRQ resources above. BT's shared memory is managed through the connectivity subsystem; the shown Bluetooth node does not provide a standalone `memory-region` property.
- `sound-up` loads `snd-soc-mt6897-afe`, `snd-soc-mt6368`, `snd-soc-aw88395`, and `mt6897-mt6368`, then reads `factory/aw_cali.bin` from persist read-only and applies `Amp0..3 Calib`. It does not open a Bluetooth PCM stream or activate HFP. The script is not an Android call-audio bridge.
- Patch 0162 implements MT6368 analog input/preamp/ADC capture; its commit description explicitly leaves several other paths unimplemented. ADC/preamp selectors remain disconnected until configured by the sound card. It helps identify microphone-side requirements but supplies neither a Bluetooth decoder nor HFP lifecycle control.
- These extra files do not yet demonstrate iPhone HFP audio working under buntOS. The minimal repair proposal remains a Lenovo userspace stream adapter, contingent on observing prepare/trigger and actual packets; no Linux DT, calibration script or kernel patch was applied to Android.

## Sources

- https://github.com/blackmallangcow/buntos-TB375FC/blob/main/kernel/tb375fc/patches/0086-Bluetooth-btmtkbeif-add-the-MediaTek-shared-memory-HCI-transport.patch
- https://github.com/blackmallangcow/buntos-TB375FC/blob/main/kernel/tb375fc/patches/0163-ASoC-mediatek-add-the-MT6897-AFE-and-its-machine-driver.patch
- https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_mt6897/blob/76792af3e1fefabd34be6dd684bfc9facc4d5b17/kernel/kernel_device_modules-6.1/sound/soc/mediatek/common/mtk-btcvsd.c
- https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_mt6897/blob/76792af3e1fefabd34be6dd684bfc9facc4d5b17/kernel/kernel_device_modules-6.1/sound/soc/mediatek/mt6897/mt6897-dai-hostless.c
