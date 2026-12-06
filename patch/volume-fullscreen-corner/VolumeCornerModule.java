package io.github.mossback360.volumecorner;

import android.content.Context;
import android.util.Log;
import android.view.View;
import java.lang.reflect.Method;
import io.github.libxposed.api.XposedModule;

public final class VolumeCornerModule extends XposedModule {
 private static final String TAG="FixoVolumeCorner";
 private boolean logged;
 @Override public void onPackageLoaded(PackageLoadedParam p) {
  if(!p.isFirstPackage() || !"com.android.systemui".equals(p.getPackageName())) return;
  try {
   Class<?> cls=Class.forName("com.oplus.systemui.volume.utils.VolumeBlurManager",false,p.getDefaultClassLoader());
   Method target=cls.getDeclaredMethod("getVolumePanelBackground",Context.class,boolean.class,View.class,int.class,float.class);
   Method getProp=Class.forName("android.os.SystemProperties").getDeclaredMethod("get",String.class,String.class);
   hook(target).intercept(chain->{
    String spec=(String)getProp.invoke(null,"ro.oplus.display.rc.size","");
    float radius;
    try { radius=Float.parseFloat(spec.split(",")[0].trim()); }
    catch(RuntimeException invalid){ return chain.proceed(); }
    if(!Float.isFinite(radius) || radius<0) return chain.proceed();
    Object[] args=chain.getArgs().toArray();
    if(!logged){ Log.i(TAG,"panel background radius "+args[4]+" -> "+radius+" px, spec="+spec);logged=true; }
    args[4]=radius;
    return chain.proceed(args);
   });
   Log.i(TAG,"Installed background-only hook; volume bar geometry unchanged");
  } catch(Throwable e){Log.e(TAG,"Hook unavailable; kept stock behavior",e);}
 }
}
