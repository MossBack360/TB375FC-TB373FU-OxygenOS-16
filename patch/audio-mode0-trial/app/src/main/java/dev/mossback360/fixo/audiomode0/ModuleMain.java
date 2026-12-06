package dev.mossback360.fixo.audiomode0;

import android.os.IBinder;
import android.util.Log;
import io.github.libxposed.api.XposedModule;
import java.lang.reflect.Method;
import java.util.concurrent.atomic.AtomicBoolean;

public final class ModuleMain extends XposedModule {
    private static final String TAG = "FixOAudioMode0Trial";
    private final AtomicBoolean registered = new AtomicBoolean();

    @Override
    public void onModuleLoaded(ModuleLoadedParam param) {
        if (android.os.Process.myUid() == android.os.Process.SYSTEM_UID) register(ClassLoader.getSystemClassLoader());
    }

    @Override
    public void onPackageLoaded(PackageLoadedParam param) {
        if (android.os.Process.myUid() == android.os.Process.SYSTEM_UID) register(param.getDefaultClassLoader());
    }

    @Override
    public void onPackageReady(PackageReadyParam param) {
        if (android.os.Process.myUid() == android.os.Process.SYSTEM_UID) register(param.getClassLoader());
    }

    private void register(ClassLoader loader) {
        if (registered.get()) return;
        try {
            Class<?> service = Class.forName("com.android.server.audio.AudioService", false, loader);
            Method method = service.getDeclaredMethod("setOriginalMode", int.class, IBinder.class,
                    String.class, int.class, int.class, boolean.class);
            deoptimize(method);
            hook(method).intercept(chain -> {
                int mode = (Integer) chain.getArg(0);
                if (mode != 2 || !"com.android.server.telecom".equals(chain.getArg(2)) || !enabled()) {
                    return chain.proceed();
                }
                log(Log.INFO, TAG, "trial: Telecom mode 2 -> 0");
                return chain.proceed(new Object[] { 0, chain.getArg(1), chain.getArg(2),
                        chain.getArg(3), chain.getArg(4), chain.getArg(5) });
            });
            registered.set(true);
            log(Log.INFO, TAG, "AudioService mode trial registered (off by default)");
        } catch (Throwable error) {
            log(Log.ERROR, TAG, "registration failed", error);
        }
    }

    private boolean enabled() {
        try {
            Class<?> props = Class.forName("android.os.SystemProperties");
            Method get = props.getDeclaredMethod("getBoolean", String.class, boolean.class);
            return (Boolean) get.invoke(null, "debug.fixo.hfp_mode0_trial", false);
        } catch (Throwable error) {
            return false;
        }
    }
}
