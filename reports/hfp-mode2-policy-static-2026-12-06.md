# HFP MODE_IN_CALL audit, 2026-12-06

Read-only investigation; no device state or audio module changed.

## Evidence

The exact Lenovo `audio.primary.mediatek.so` already extracted in ignored `out/hfp-audio-native-2026-12-05` has SHA-256 `a6d238b89d70d7695f5908e32c404aee3e02378544fab5affb8481ff80d3fa91`. Capstone/ELF disassembly was saved under ignored `out/mode2-hal-static-2026-12-06`.

`AudioALSAHardware::setMode(int)` at `0x2437a0` delegates to `AudioALSAStreamManager::updateAudioModePolicy(audio_mode_t)` and `setMode(audio_mode_t)`.

`updateAudioModePolicy` at `0x304510` writes byte `this+0x18d` to 1 for mode 2 or 4, writes 0 for mode 0, and preserves its prior value for other modes, including mode 3. The stock diagnostic format at `0xdda46` identifies this field as `mPhoneCallControllerStatusPolicy`, alongside `mAudioModePolicy`. This is an actual vendor call-policy state, not a guessed generic mute flag. Mode 2 to mode 3 alone therefore does not clear this particular policy latch; this does not establish that every clean-start mode 3 call must fail.

`AudioALSAStreamManager::setMode` at `0x2f3300` includes special call-mode branches: input suspend and standby at `0x2f3588` / `0x2f359c`, output suspend at `0x2f3620`, and call-controller / SmartPA state management. Importantly, it also contains output resume at `0x2f3d24` and input resume at `0x2f3d70`. Suspension by itself is NOT proof of permanent mute; additional runtime tracing would be needed to identify the precise branch or route responsible for sustained silence.

Earlier exact HAL audit in `iphone-hfp-audio-route-2026-12-05.md` established that `hfp_enable`, `hfp_set_sampling_rate`, and `hfp_volume` are consumed and return `-ENOSYS`, without activating the BTCVSD route. Default live calls opened Hostless_Speech / echo-reference PCMs, while the later explicit BTCVSD/mSBC duplex bridge was verified clear in both directions by the user. MODE_NORMAL also restored local test-tone audibility during a call.

## Public source cross-check

Android 16 QPR2 `AudioPolicyManager::setPhoneState` explicitly invokes `updateCallRouting` for MODE_IN_CALL, and disconnects telephony audio sources on leaving that mode. Its media/sonification muting has a scheduled unmute and must not be described as intended permanent global silence.

Source: https://android.googlesource.com/platform/frameworks/av/+/refs/heads/android16-qpr2-release/services/audiopolicy/managerdefault/AudioPolicyManager.cpp

This upstream file explains the generic mode semantics; it is not proof that the shipped OPlus policy binary is identical.

## Bounded conclusion

There is concrete evidence of a mismatched userspace path: entering mode 2 selects a vendor phone-call policy, while the HF-client control keys that should activate the incoming Bluetooth voice path are unimplemented. The working repair clears the call policy through MODE_NORMAL and bridges the independently verified BTCVSD speech endpoint to normal playback/capture. This does not prove that the MTK kernel, hardware, or firmware cannot support native HFP Client routing.

The exact persistent-silence decision inside the vendor call controller remains unconfirmed. If native mode-2 support is later pursued, trace the call-controller route and resume conditions, then implement the missing HF-client parameter mapping; do not blindly delete all suspend calls or globally rewrite every mode-2 request.
