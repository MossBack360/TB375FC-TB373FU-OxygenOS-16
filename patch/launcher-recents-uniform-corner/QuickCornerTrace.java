package io.github.mossback360.quickcornertrace;
import android.util.Log;
import android.graphics.Matrix;
import android.view.View;
import android.view.ViewParent;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import io.github.libxposed.api.XposedModule;

/** Uniform physical radius at OPlus task-thumbnail drawing, including grid paths. */
public final class QuickCornerTrace extends XposedModule {
 private static final String TAG="FixoQuickCornerTrace";
 private boolean installed;
 private int samples;
 private int liveSamples;
 private final ThreadLocal<Object> liveTask=new ThreadLocal<>();
 private static Field field(Class<?> c,String n)throws Exception{
  for(Class<?> t=c;t!=null;t=t.getSuperclass())try{Field f=t.getDeclaredField(n);f.setAccessible(true);return f;}catch(NoSuchFieldException ignored){}
  throw new NoSuchFieldException(n);
 }
 private synchronized void install(ClassLoader loader){
  if(installed)return;
  try{
   Method prop=Class.forName("android.os.SystemProperties").getDeclaredMethod("get",String.class,String.class);
   Class<?> thumb=Class.forName("com.android.quickstep.views.OplusTaskThumbnailViewImpl",false,loader);
   Field normal=field(thumb,"normalTaskViewCornerRadius"),split=field(thumb,"splitTaskViewCornerRadius"),params=field(thumb,"mFullscreenParams");
   Field[] arrays={field(thumb,"viewRadiusArray"),field(thumb,"viewRadiusTop"),field(thumb,"viewRadiusBottom")};
   Class<?> drawParams=Class.forName("com.android.quickstep.views.TaskView$FullscreenDrawParams",false,loader);
   Field innerScale=field(drawParams,"mScale");
   Method calculate=thumb.getDeclaredMethod("calculateCornerRadius");
   hook(calculate).intercept(chain->{
    Object original=chain.proceed();
    try{
     if(!"1".equals(prop.invoke(null,"debug.fixo.recents.uniformcorner","0")))return original;
     String value=(String)prop.invoke(null,"ro.oplus.display.rc.size","");
     String[] pieces=value.split(",");if(pieces.length!=4)return original;
     float target=Float.POSITIVE_INFINITY;
     for(String piece:pieces){float f=Float.parseFloat(piece.trim());if(!Float.isFinite(f)||f<0)return original;target=Math.min(target,f);}
     View view=(View)chain.getThisObject();float sx=1f,sy=1f;
     for(View v=view;v!=null;){
      sx*=Math.abs(v.getScaleX());sy*=Math.abs(v.getScaleY());
      ViewParent parent=v.getParent();v=parent instanceof View?(View)parent:null;
     }
     Object fp=params.get(view);float inner=fp==null?1f:Math.abs(innerScale.getFloat(fp));sx*=inner;sy*=inner;
     if(!Float.isFinite(sx)||!Float.isFinite(sy)||sx<=0.0001f||sy<=0.0001f)return original;
     float rx=target/sx,ry=target/sy,r=(float)Math.sqrt(rx*ry);
     normal.setFloat(view,r);split.setFloat(view,r);
     for(Field array:arrays){float[] values=(float[])array.get(view);if(values!=null)for(int i=0;i<values.length;i++)values[i]=(i%2==0)?rx:ry;}
     if(samples++<8)Log.i(TAG,"UNIFORM thumbnail original="+original+" targetPx="+target+" totalScale="+sx+"/"+sy+" localRadius="+rx+"/"+ry);
     return r;
    }catch(Throwable error){Log.e(TAG,"Uniform corner sample failed",error);return original;}
   });
   Class<?> simulator=Class.forName("com.android.quickstep.util.TaskViewSimulator",false,loader);
   Field matrix=field(simulator,"mMatrix");
   Method builder=null;
   for(Method m:simulator.getDeclaredMethods())if(m.getName().equals("onBuildTargetParams")&&m.getParameterCount()==3){builder=m;break;}
   if(builder==null)throw new NoSuchMethodException("TaskViewSimulator.onBuildTargetParams");
   hook(builder).intercept(chain->{
    Object previous=liveTask.get();liveTask.set(chain.getThisObject());
    try{return chain.proceed();}finally{if(previous==null)liveTask.remove();else liveTask.set(previous);}
   });
   hook(simulator.getDeclaredMethod("getCurrentCornerRadius")).intercept(chain->{
    Object original=chain.proceed();
    if(liveTask.get()!=chain.getThisObject()||!"1".equals(prop.invoke(null,"debug.fixo.recents.uniformcorner","0")))return original;
    try{
     String[] pieces=((String)prop.invoke(null,"ro.oplus.display.rc.size","")).split(",");
     if(pieces.length!=4)return original;
     float target=Float.POSITIVE_INFINITY;
     for(String piece:pieces){float f=Float.parseFloat(piece.trim());if(!Float.isFinite(f)||f<0)return original;target=Math.min(target,f);}
     float[] values=new float[9];((Matrix)matrix.get(chain.getThisObject())).getValues(values);
     float sx=(float)Math.hypot(values[Matrix.MSCALE_X],values[Matrix.MSKEW_Y]);
     float sy=(float)Math.hypot(values[Matrix.MSKEW_X],values[Matrix.MSCALE_Y]);
     float scale=(float)Math.sqrt(sx*sy);
     if(!Float.isFinite(scale)||scale<=0.0001f)return original;
     float r=target/scale;
     if(liveSamples++<8)Log.i(TAG,"UNIFORM live-app original="+original+" targetPx="+target+" matrixScale="+sx+"/"+sy+" localRadius="+r);
     return r;
    }catch(Throwable error){Log.e(TAG,"Live corner calculation failed",error);return original;}
   });
   Log.i(TAG,"Live task build deoptimized="+deoptimize(builder));
   installed=true;Log.i(TAG,"Installed uniform thumbnail and live-app corners v0.7");
  }catch(Throwable error){Log.e(TAG,"Uniform corner setup failed",error);log(Log.WARN,TAG,"Uniform corner setup failed",error);}
 }
 @Override public void onPackageLoaded(PackageLoadedParam p){if("com.android.launcher".equals(p.getPackageName()))install(p.getDefaultClassLoader());}
 @Override public void onPackageReady(PackageReadyParam p){if("com.android.launcher".equals(p.getPackageName()))install(p.getClassLoader());}
}
