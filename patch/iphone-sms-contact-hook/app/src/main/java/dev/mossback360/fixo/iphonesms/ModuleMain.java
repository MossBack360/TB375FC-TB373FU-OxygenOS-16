package dev.mossback360.fixo.iphonesms;

import android.content.Context;
import android.database.Cursor;
import android.provider.ContactsContract.CommonDataKinds.Phone;
import android.provider.ContactsContract.CommonDataKinds.Nickname;
import android.provider.ContactsContract.Data;
import android.provider.ContactsContract.RawContacts;
import android.telephony.PhoneNumberUtils;
import android.util.Log;
import io.github.libxposed.api.XposedModule;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.text.Normalizer;
import java.util.HashSet;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.atomic.AtomicBoolean;
import dalvik.system.BaseDexClassLoader;

public final class ModuleMain extends XposedModule {
    private static final String TAG = "FixOIphoneSmsContact";
    private static final String TARGET = "com.oplus.internal.telephony.OplusSmsDispatchersControllerImpl";
    private static final String IPHONE_CONTACT_ACCOUNT = "com.android.bluetooth.pbapsink";
    private final AtomicBoolean registered = new AtomicBoolean();
    private final AtomicBoolean watcherRegistered = new AtomicBoolean();

    @Override
    public void onModuleLoaded(ModuleLoadedParam param) {
        Log.i(TAG, "module loaded in " + param.getProcessName());
        if ("com.android.phone".equals(param.getProcessName())) {
            watchClassLoading();
            watchTelephonyService();
            register(ClassLoader.getSystemClassLoader());
            register(Thread.currentThread().getContextClassLoader());
        }
    }

    @Override
    public void onPackageLoaded(PackageLoadedParam param) {
        if ("com.android.phone".equals(param.getPackageName())) {
            Log.i(TAG, "phone package loaded");
            register(param.getDefaultClassLoader());
        }
    }

    @Override
    public void onPackageReady(PackageReadyParam param) {
        if ("com.android.phone".equals(param.getPackageName())) {
            Log.i(TAG, "phone package ready");
            register(param.getClassLoader());
        }
    }

    private void register(ClassLoader loader) {
        if (registered.get() || loader == null) return;
        try {
            registerClass(Class.forName(TARGET, false, loader));
        } catch (ClassNotFoundException error) {
            Log.i(TAG, "OPlus telephony class pending; load watcher active");
            watchClassLoading();
        } catch (Throwable error) {
            Log.w(TAG, "OPlus SMS hook unavailable: " + error.getClass().getSimpleName());
        }
    }

    private void watchClassLoading() {
        if (!watcherRegistered.compareAndSet(false, true)) return;
        try {
            for (Method method : new Method[] {
                    ClassLoader.class.getDeclaredMethod("loadClass", String.class),
                    ClassLoader.class.getDeclaredMethod("loadClass", String.class, boolean.class),
                    BaseDexClassLoader.class.getDeclaredMethod("findClass", String.class)}) {
                hook(method).intercept(chain -> {
                    Object result = chain.proceed();
                    if (TARGET.equals(chain.getArg(0)) && result instanceof Class<?>) {
                        registerClass((Class<?>) result);
                    }
                    return result;
                });
            }
            Log.i(TAG, "target class load watcher registered");
        } catch (Throwable error) {
            watcherRegistered.set(false);
            Log.w(TAG, "class load watcher unavailable: " + error.getClass().getSimpleName());
        }
    }

    private void watchTelephonyService() {
        try {
            Class<?> serviceManager = Class.forName("android.os.ServiceManager");
            for (Method method : serviceManager.getDeclaredMethods()) {
                if (!"addService".equals(method.getName()) || method.getParameterCount() < 2) continue;
                if (method.getParameterTypes()[0] != String.class) continue;
                hook(method).intercept(chain -> {
                    if ("oplus_telephony_ext".equals(chain.getArg(0))) {
                        Object binder = chain.getArg(1);
                        if (binder != null) {
                            Log.i(TAG, "telephony extension service registered in phone process");
                            register(binder.getClass().getClassLoader());
                        }
                    }
                    return chain.proceed();
                });
            }
            Log.i(TAG, "telephony service registration watcher active");
        } catch (Throwable error) {
            Log.w(TAG, "telephony service watcher unavailable: " + error.getClass().getSimpleName());
        }
    }

    private void registerClass(Class<?> type) {
        if (!registered.compareAndSet(false, true)) return;
        try {
            Method target = type.getDeclaredMethod("injectSmsFromPtc", String.class, String.class);
            deoptimize(target);
            hook(target).intercept(chain -> {
                String title = (String) chain.getArg(1);
                if (title == null || title.isEmpty() || isNumericAddress(title)) return chain.proceed();
                try {
                    Context context = getPhoneContext(chain.getThisObject(), type);
                    String number = findPreferredNumber(context, title);
                    if (number == null) {
                        Log.i(TAG, "name-only SMS: no unambiguous contact phone; original route kept");
                        return chain.proceed();
                    }
                    Log.i(TAG, "name-only SMS: contact phone applied");
                    return chain.proceed(new Object[] {chain.getArg(0), number});
                } catch (Throwable error) {
                    Log.w(TAG, "contact lookup unavailable: " + error.getClass().getSimpleName());
                    return chain.proceed();
                }
            });
            Log.i(TAG, "OPlus iPhone SMS injection hook registered");
        } catch (Throwable error) {
            registered.set(false);
            Log.w(TAG, "OPlus SMS hook unavailable: " + error.getClass().getSimpleName());
        }
    }

    private static Context getPhoneContext(Object owner, Class<?> type) throws Exception {
        Field field = type.getDeclaredField("mPhone");
        field.setAccessible(true);
        Object phone = field.get(owner);
        if (phone == null) return null;
        Method method = phone.getClass().getMethod("getContext");
        return (Context) method.invoke(phone);
    }

    private static String findPreferredNumber(Context context, String title) {
        if (context == null) return null;
        String wanted = normalizeName(title);
        if (wanted.isEmpty()) return null;
        Set<Long> iphoneRawContactIds = new HashSet<>();
        try (Cursor cursor = context.getContentResolver().query(
                RawContacts.CONTENT_URI, new String[] {RawContacts._ID},
                RawContacts.ACCOUNT_TYPE + "=?", new String[] {IPHONE_CONTACT_ACCOUNT}, null)) {
            if (cursor == null) return null;
            while (cursor.moveToNext()) iphoneRawContactIds.add(cursor.getLong(0));
        }
        if (iphoneRawContactIds.isEmpty()) return null;
        Set<Long> nicknameIds = new HashSet<>();
        try (Cursor cursor = context.getContentResolver().query(
                Data.CONTENT_URI, new String[] {Nickname.NAME, Nickname.RAW_CONTACT_ID},
                Data.MIMETYPE + "=?", new String[] {Nickname.CONTENT_ITEM_TYPE}, null)) {
            if (cursor != null) while (cursor.moveToNext()) {
                long id = cursor.getLong(1);
                if (iphoneRawContactIds.contains(id) && wanted.equals(normalizeName(cursor.getString(0)))) {
                    nicknameIds.add(id);
                }
            }
        }
        Map<Long, Map<String, Integer>> displayMatches = new HashMap<>();
        Map<Long, Map<String, Integer>> nicknameMatches = new HashMap<>();
        try (Cursor cursor = context.getContentResolver().query(
                Phone.CONTENT_URI, new String[] {Phone.DISPLAY_NAME, Phone.NUMBER, Phone.RAW_CONTACT_ID,
                        Phone.IS_SUPER_PRIMARY, Phone.IS_PRIMARY, Phone.TYPE},
                null, null, null)) {
            if (cursor == null) return null;
            while (cursor.moveToNext()) {
                long id = cursor.getLong(2);
                if (!iphoneRawContactIds.contains(id)) continue;
                boolean displayMatch = wanted.equals(normalizeName(cursor.getString(0)));
                if (!displayMatch && !nicknameIds.contains(id)) continue;
                String number = PhoneNumberUtils.normalizeNumber(cursor.getString(1));
                if (number == null || countDigits(number) < 3) continue;
                int rank = cursor.getInt(3) != 0 ? 4
                        : cursor.getInt(4) != 0 ? 3
                        : cursor.getInt(5) == Phone.TYPE_MOBILE ? 2 : 1;
                Map<Long, Map<String, Integer>> matches = displayMatch ? displayMatches : nicknameMatches;
                matches.computeIfAbsent(id, ignored -> new HashMap<>()).merge(number, rank, Math::max);
            }
        }
        Map<Long, Map<String, Integer>> matches = displayMatches.isEmpty() ? nicknameMatches : displayMatches;
        if (matches.size() != 1) return null;
        Map<String, Integer> numbers = matches.values().iterator().next();
        String selected = null;
        int bestRank = 0;
        boolean tie = false;
        for (Map.Entry<String, Integer> entry : numbers.entrySet()) {
            if (entry.getValue() > bestRank) {
                bestRank = entry.getValue();
                selected = entry.getKey();
                tie = false;
            } else if (entry.getValue() == bestRank) {
                tie = true;
            }
        }
        return tie ? null : selected;
    }

    private static String normalizeName(String value) {
        if (value == null) return "";
        return Normalizer.normalize(value, Normalizer.Form.NFKC)
                .replaceAll("\\s+", "").toLowerCase(Locale.ROOT);
    }

    private static int countDigits(String value) {
        int count = 0;
        for (int i = 0; i < value.length(); i++) if (Character.isDigit(value.charAt(i))) count++;
        return count;
    }

    private static boolean isNumericAddress(String value) {
        if (value.indexOf('+') > 0) return false;
        for (int i = 0; i < value.length(); i++) {
            char ch = value.charAt(i);
            if (ch >= '0' && ch <= '9') continue;
            if (ch == '(' || ch == ')' || ch == '-') continue;
            if (ch == '+' && i == 0) continue;
            return false;
        }
        return true;
    }
}
