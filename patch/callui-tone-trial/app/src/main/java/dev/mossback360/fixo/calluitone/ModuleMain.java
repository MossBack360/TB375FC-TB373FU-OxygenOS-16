package dev.mossback360.fixo.calluitone;

import android.app.Activity;
import android.media.AudioManager;
import android.media.ToneGenerator;
import android.provider.Settings;
import android.util.Log;
import io.github.libxposed.api.XposedModule;
import java.lang.reflect.Method;
import java.util.concurrent.atomic.AtomicBoolean;

public final class ModuleMain extends XposedModule {
    private static final String TAG = "FixOCallUiToneTrial";
    private static final String KEY = "fixo_callui_tone_seq";
    private static final String STREAM_KEY = "fixo_callui_tone_stream";
    private final AtomicBoolean monitorStarted = new AtomicBoolean();

    @Override
    public void onPackageLoaded(PackageLoadedParam param) {
        if (!"com.google.android.dialer".equals(param.getPackageName())) return;
        try {
            Method resume = Activity.class.getDeclaredMethod("onResume");
            hook(resume).intercept(chain -> {
                Object result = chain.proceed();
                Object owner = chain.getThisObject();
                if (owner instanceof Activity) {
                    startMonitor((Activity) owner);
                }
                return result;
            });
            log(Log.INFO, TAG, "onResume hook registered in Google Dialer");
        } catch (Throwable error) {
            log(Log.ERROR, TAG, "hook registration failed", error);
        }
    }

    private void startMonitor(Activity activity) {
        if (!monitorStarted.compareAndSet(false, true)) return;
        android.content.Context context = activity.getApplicationContext();
        Thread monitor = new Thread(() -> {
            String previous = Settings.Global.getString(context.getContentResolver(), KEY);
            log(Log.INFO, TAG, "CallUI monitor ready, initial sequence=" + previous);
            while (true) {
                try {
                    Thread.sleep(350);
                    String current = Settings.Global.getString(context.getContentResolver(), KEY);
                    if (current != null && !current.equals(previous)) {
                        previous = current;
                        playTone(context);
                    }
                } catch (Throwable error) {
                    log(Log.ERROR, TAG, "CallUI monitor stopped", error);
                    return;
                }
            }
        }, "FixOCallUiToneTrial");
        monitor.setDaemon(true);
        monitor.start();
    }

    private void playTone(android.content.Context context) {
        ToneGenerator tone = null;
        try {
            String choice = Settings.Global.getString(context.getContentResolver(), STREAM_KEY);
            int stream = "music".equals(choice) ? AudioManager.STREAM_MUSIC
                    : "alarm".equals(choice) ? AudioManager.STREAM_ALARM
                    : "notification".equals(choice) ? AudioManager.STREAM_NOTIFICATION
                    : AudioManager.STREAM_VOICE_CALL;
            tone = new ToneGenerator(stream, 80);
            boolean accepted = tone.startTone(ToneGenerator.TONE_PROP_BEEP, 700);
            log(Log.INFO, TAG, "tone requested stream=" + stream + " accepted=" + accepted);
            Thread.sleep(850);
            tone.stopTone();
        } catch (Throwable error) {
            log(Log.ERROR, TAG, "voice-call tone failed", error);
        } finally {
            if (tone != null) tone.release();
        }
    }
}
