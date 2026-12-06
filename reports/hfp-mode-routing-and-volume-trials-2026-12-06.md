# HFP mode, lifecycle and volume trials — 2026-12-06

## Latest state: exact v0.5 restored

The owner requested returning to the mode2-audible state before volume-link
experiments. Restored the exact preserved v0.5 ZIP, SHA-256
`c6ca8208f69ce050060cdcc7d94ef59cd2b8de11e0f390f6fa7af9d260fd4a06`.
All six deployed payload hashes (JAR, monitor JS, codec JS, service, metadata,
Frida executable) match that ZIP. JAR SHA-256 is
`36899e72f0a83219605a27462d57a8241b967d2696319a113482c80b4156c6fc`.
`persist.fixo.hfp_mode3_trial` is cleared. One Java helper and one native monitor
are armed; the idle AudioPolicy mode is NORMAL. HAL PID19992 is unchanged.

v0.5 keeps framework mode2 but maps mode2 to0 inside the HAL during HFP. It uses
MEDIA playback and fixed AudioTrack volume0.35, without later software PCM gain
or codec-ready gating. This is an exact recovery of the previously heard build,
not a combined successor. New audible verification after rollback is pending.
The owner subsequently reported that the exact rollback was still silent.
Restoring package hashes did not reproduce the earlier audible runtime state.
The superseded v0.10 payload and logs were backed up in the module before
replacement. Stop the earlier mode3 test; subsequent tests refer to v0.5.

The change sequence matters: v0.6 first switched MEDIA to VOICE_COMMUNICATION;
speech was heard but volume was already irregular. v0.7 and later then changed
gain and lifecycle behavior. No single later change has been proven to explain
all silence reports; do not state that PCM counters alone establish a working
render path.

### Runtime preconditions under investigation

The earlier audible v0.5 test reused an already-connected, previously audible
v0.3 HFP call and manually sent `hfp_enable=true`; it was not a verified fresh
call startup. v0.3 had used global mode0. Its preserved teardown log also shows
MODE=2/BRIDGE_STOPPED before v0.5 installation, so it is not established that
the initial v0.5 test simply inherited global mode0. Do not claim that as a
confirmed cause. Codec, hardware-route and AudioPolicy transition state remain
possible differences.

During a new active v0.5 call, verified BRIDGE_STARTED and actual AudioPolicy
IN_CALL, then manually called AudioSystem.setPhoneState(0,1000) without changing
files or volume. AudioPolicy now reports NORMAL. Owner hearing result pending;
keep the same call for the next comparison and do not force2 after it ends.
The installed package remains exact v0.5, so its next automatic startup still
requests mode2. This is a transient diagnostic, not another installed patch.

## Owner reports and scope

The owner has independently tested Discord on the tablet. New failures concern
iPhone Discord/video calls selected to the tablet, wired-headphone speaker
selection, and whether the repair affects unrelated calls. Preserve these as
separate cases. Do not conclude that the tablet's ordinary MODE_IN_COMMUNICATION
is broken from a test conducted after an HFP MODE_IN_CALL session.

The v0.2 bridge starts on native `hfp_enable=true`, globally calls
`AudioSystem.setPhoneState(0,1000)`, and plays decoded mSBC through a MEDIA
AudioTrack. Therefore it is not active for every independent VoIP call, but its
mode override is global during an active HFP bridge. Concurrent calls and headset
routing cannot be declared unaffected. The media player did not consume
`hfp_volume`, nor explicitly follow CallUI communication-device selection.

## Confirmed new findings

1. During the first iPhone Discord sample, rate=16000, ON at uptime17830121,
   OFF17830256, ON17830426, then BRIDGE_STOPPED17831088. The new ON arrived
   during old-session cleanup and was lost. This is a confirmed lifecycle bug,
   not evidence that Discord requires a different codec.
2. v0.3 preserves the desired state and a connection epoch. Its next test still
   failed: PCM opened, first read returned -1, both byte counters were zero;
   sampling-rate configuration arrived only afterward. Manually starting again
   after the WBS link settled restored audible Discord speech, owner-confirmed.
3. v0.5 retained framework mode2 while mapping mode2 to mode0 only inside the
   Lenovo HAL when HFP was ON. Owner confirmed audible speaker speech.
   `dumpsys media.audio_policy` explicitly reported AUDIO_MODE_IN_CALL;
   AudioService owner metadata alone was not used to establish the actual mode.
   This was an initial success, NOT a fully validated native-mode repair.
4. v0.6 used VOICE_COMMUNICATION. Owner confirmed speech and call-volume UI,
   but loudness was ineffective/nonlinear and iPhone volume did not synchronize.
5. v0.7/v0.8/v0.9 owner reports were silent. v0.8/v0.9 logs include nonzero PCM
   peaks routed to device type2 (speaker), but later connection transitions and
   byte-zero failures also occurred. Do not reduce every silent observation to
   the same cause. Nonzero bytes/peaks are NOT audible-output validation.
6. A later v0.8 connection exhausted two retries at19075765; actual16000-rate
   configuration arrived19079702. v0.9 gates startup on both HFP ON and codec
   configuration, supports either event order, rejects unsupported rates, and
   lets a late rate event start an otherwise stopped session. This logic has
   runtime log hits; stable audible reconnection remains unverified.
7. HAL PID changed from1044 to19992 during this session. No corresponding fatal
   stack was found in the inspected crash-buffer excerpt. Cause is unconfirmed.
   Future probes and FD checks must resolve the current PID dynamically. Early
   trial cleanup briefly left old injectors; these were explicitly stopped
   before rearming a single monitor. Do not overlap native mode-hook monitors.

## Superseded mode3 experiment

v0.10-clean-mode3-test was installed under `fixo_hfp_pcm_bridge`; mode3 is requested
after the HFP monitor first clears the HAL to mode0. Playback uses
VOICE_COMMUNICATION with explicit PCM gain. The pre-existing system Hook's
`persist.fixo.hfp_mode3_trial` was temporarily enabled, translating Telecom's
mode2 request to3; it does not intercept independent app mode3 requests, but it
is NOT restricted by PhoneAccount to HFP. Disable this property on rollback.

Why try it: framework mode2 establishes telephony RX/TX routing in addition to
the HAL mode. A clean0-to3 path differs from the historical2-to3 test whose
vendor call-policy latch was not cleared. This is a hypothesis under test,
not a claim that native HFP routing has been fixed.

The owner was asked for a fresh iPhone Discord call; result pending. A bounded
host AudioPolicy/AudioFlinger sampler completed while idle (NORMAL only); it
does NOT provide active-call evidence. Raw files remain private on the PC.

## Artifacts and verification

- Source: `patch/iphone-hfp-auto-bridge/versions/`; original v0.2 Java preserved
  at its root. Its all-zero untracked working copy was recovered from the
  successful original PC build; zero copy preserved in ignored diagnostics.
- Trial ZIPs: ignored `out/hfp-mode-routing-20261206/`, originals also retained
  in PC `C:/Users/GY/Documents/GitHub/temp/hfp-*-20261206/` build directories.
- Tested package hashes: `patch/iphone-hfp-auto-bridge/versions/checksums.json`.
- Rebuild: `patch/iphone-hfp-auto-bridge/build_variant.py`, pinned v0.2 input ZIP,
  Android SDK JAR, javac and d8. PCM gain tests passed mute, full-scale, monotonic
  gain and frame alignment. Audio signal data are not recorded to files.
- Device rollback folders preserve the previous JAR, metadata and logs inside
  the module. Native HAL/kernel/system libraries were not replaced.
- No v9 ROM tree or image changes for these experiments.

## Remaining / rollback

Standard mode and gain are not stable. Wired headset speaker switching,
headset microphone, Bluetooth headset, iPhone volume synchronization, video
calls, independent/concurrent VoIP and restart/reconnect regressions are still
open. Do not move these trial ZIPs into the stable archive.

To recover the known baseline: end HFP audio, wait for bridge cleanup, stop only
this module's helper/injectors, restore v0.2 from its preserved package/device
rollback, clear `persist.fixo.hfp_mode3_trial`, then restart this module or reboot.
Resolve the live HAL PID and ensure no PCM85 is held before replacing helpers.
The owner-confirmed baseline still uses global MODE_NORMAL and has the known
lifecycle/volume limitations; rollback is recovery, not a claim those are fixed.
