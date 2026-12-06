# Experimental iPhone HFP downlink bridge

## Duplex test confirmed

The owner subsequently confirmed clear microphone uplink in a 12-second test. `HfpPcmDuplex.java` adds 16kHz/mono MIC AudioRecord and writes it over the same local Unix socket. `trial_btcvsd_duplex.py` adds Lenovo TX_Begin(0,16000,1), TX mSBC processing of 240-byte PCM chunks into 60-byte packets, and BTCVSD playback writes. Measured 1575 encoded/written TX frames, mic RMS388.74/peak5384. Both Tx/Rx IRQ Received=1 and Timeout=0; original NB/Bypass restored. Downlink was active during the test, but the user was asked specifically to verify microphone output, and confirmed it clearly audible to the other party. This remains a bounded prototype; automatic start/stop and prolonged duplex/echo testing are still required.

The Java helper printed MIC_BYTES=380640 and MIC_STOP=IOException on socket closure; the shell later reported Killed. Investigate helper termination and robust resource cleanup before considering it production-ready. No call audio was saved.

Owner confirmed audible iPhone call speech on TB375FC/OxygenOS v8, 2026-12-06. This preserves the successful 12-second experiment, not an automatically running or complete call-audio fix.

Path: stock BTCVSD card0/device85 capture, WB/BYPASS=0 → Lenovo AudioBTCVSDControl mSBC processing → local abstract Unix socket `fixo_hfp_pcm` → Java AudioTrack, 16kHz mono S16_LE. Transient AudioSystem phone mode NORMAL permits speaker playback; mode must be restored to the current AudioService owner mode afterwards. The stock kernel/vendor library remain unchanged.

`trial_btcvsd_speaker.py` is the successful Frida orchestrator. Its Python dependency directories are currently resolved beside the script (`frida-py`); run it from the corresponding local `out/hfp-audio-native-2026-12-05/` workspace or supply that dependency path. `HfpPcmSpeaker.java` is compiled with javac + Android SDK jar, then d8 into HfpPcmSpeaker.jar. Run the Java app_process speaker first, then the Python orchestrator with argument `sample` while an iPhone call has selected the tablet. An existing local Frida server and ADB forward tcp27042 are needed. This uses a native vendor ABI specific to the captured HAL SHA-256 `a6d238b89d70d7695f5908e32c404aee3e02378544fab5affb8481ff80d3fa91`; do not reuse on another HAL without revalidation.

Successful sample: 320 reads, 3200 input pieces, 3196 marked valid, 1598 H2 headers, 383760 decoded bytes; Java reported PLAYED_BYTES=383760. The owner reported success. No PCM/packet files were saved. A first TCP attempt could not create a socket in the HAL domain; the abstract Unix socket succeeded without a SELinux change. The 12-second session closed capture, released codec RX, and restored NB/BYPASS values. A final manual phone-mode restoration matched the still-active MODE_IN_CALL owner before cleanup. Temporary player and Frida processes were stopped and the ADB forward removed.

Still required: automatic call start/stop, robust mode restoration when the call ends mid-test, bounded buffering and error handling, mic capture/mSBC encode/BTCVSD TX, echo control, and audio-device teardown. The test helper's Java main may leave Binder threads alive after returning, so explicitly stop its exact process after the trial. Do not install this experiment as a permanent service as-is.
