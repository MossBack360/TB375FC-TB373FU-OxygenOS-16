# HFP automatic bridge experiments

Latest device state: exact v0.5 restored at the owner's request, with its
original MEDIA playback, fixed AudioTrack0.35 and HAL-only mode conversion.
The mode3 trial property is cleared. No later gain/readiness changes were
merged into the restored package. Owner reported silence after rollback;
the earlier audible warm-call runtime is not yet reproduced. See the report.

The root `HfpAutoBridge.java` is the preserved owner-confirmed v0.2 source.
Its previous all-zero working copy was recovered from the original successful
local build on 2026-12-06; the zero copy is retained in ignored diagnostics.
Never treat the numbered experiments below as a replacement for that baseline
without checking the report and owner's result.

`versions/` preserves complete Java, monitor/codec JS and module metadata for
each experiment. Proprietary HAL files, the Frida executable and generated
packages are not committed. Original packages are in ignored
`out/hfp-mode-routing-20261206/`.

- v0.3: replay a new ON received while the preceding session is closing.
- v0.4: at most two delayed retries, plus readable native PCM error reporting.
- v0.5: framework MODE_IN_CALL; map mode 2 to 0 only inside this Lenovo HAL
  while HFP audio is enabled. Owner confirmed audible Discord speech and
  AudioPolicy reported AUDIO_MODE_IN_CALL. This is a HAL compatibility shim,
  not an implementation of the missing original HFP HAL controls.
- v0.6: VOICE_COMMUNICATION playback; owner heard speech and call-volume UI,
  but volume was ineffective/nonlinear. Experimental, not stable.
- v0.7: software volume attempt; owner reported silence. Not stable.
- v0.8: return to MEDIA playback while retaining framework mode 2; explicit
  PCM gain and four-second amplitude/route summaries. Later reconnection
  exhausted retries before the codec configuration arrived. Not stable.
- v0.9: require both HFP ON and fresh/active 16 kHz configuration. A late
  codec event can start a stopped session. Unsupported narrowband codecs are
  rejected rather than fed into mSBC. Owner still reported silence; not stable.
- v0.10: clean HAL0-to3 transition and VOICE_COMMUNICATION, with the existing
  Telecom mode3 trial Hook temporarily enabled. Superseded by owner-requested
  exact v0.5 recovery; the mode3 property is now cleared. Not stable.

`build_variant.py` requires the exact preserved v0.2 ZIP (SHA pinned in script),
Android SDK JAR, javac and d8. It creates a new output directory and runs the
PCM gain tests where present. Repacked ZIP hashes can vary with timestamps;
`versions/checksums.json` records the actual tested trial archives.

The bridge contains no audio-file recording. PCM travels only through a
tablet-local abstract Unix socket. Diagnostic summaries do not include sample
contents. Independent VoIP, wired headset speaker switching, Bluetooth headset
routing, microphone routing, repeated connections and volume synchronization
remain explicit regression requirements. No v9 ROM tree/image integration was
performed for these experiments.
