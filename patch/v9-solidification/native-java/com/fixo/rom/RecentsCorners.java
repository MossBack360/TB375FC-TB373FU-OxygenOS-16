package com.fixo.rom;
import android.graphics.Matrix;
import android.view.View;
import android.view.ViewParent;
import java.lang.reflect.Field;
public final class RecentsCorners {
 private static Field field(Class<?> c,String name)throws Exception {
  for(Class<?> k=c;k!=null;k=k.getSuperclass())try {Field f=k.getDeclaredField(name);f.setAccessible(true);return f;}catch(NoSuchFieldException missing){}
  throw new NoSuchFieldException(name);
 }
 private static float target()throws Exception {
  String spec=(String)Class.forName("android.os.SystemProperties").getDeclaredMethod("get",String.class,String.class).invoke(null,"ro.oplus.display.rc.size","");
  String[] a=spec.split(",");if(a.length!=4)throw new IllegalArgumentException(spec);
  float r=Float.POSITIVE_INFINITY;for(String s:a){float v=Float.parseFloat(s.trim());if(!Float.isFinite(v)||v<0)throw new IllegalArgumentException(spec);r=Math.min(r,v);}return r;
 }
 public static float thumbnail(Object owner,float original){
  try{
   float r=target(),sx=1,sy=1;View view=(View)owner;
   for(View v=view;v!=null;){sx*=Math.abs(v.getScaleX());sy*=Math.abs(v.getScaleY());ViewParent p=v.getParent();v=p instanceof View?(View)p:null;}
   Object params=field(owner.getClass(),"mFullscreenParams").get(owner);
   float inner=params==null?1:Math.abs(field(params.getClass(),"mScale").getFloat(params));sx*=inner;sy*=inner;
   if(!Float.isFinite(sx)||!Float.isFinite(sy)||sx<=0.0001f||sy<=0.0001f)return original;
   float rx=r/sx,ry=r/sy,value=(float)Math.sqrt(rx*ry);
   field(owner.getClass(),"normalTaskViewCornerRadius").setFloat(owner,value);
   field(owner.getClass(),"splitTaskViewCornerRadius").setFloat(owner,value);
   for(String name:new String[]{"viewRadiusArray","viewRadiusTop","viewRadiusBottom"}){
    float[] a=(float[])field(owner.getClass(),name).get(owner);if(a!=null)for(int i=0;i<a.length;i++)a[i]=(i%2==0)?rx:ry;
   }return value;
  }catch(Throwable error){return original;}
 }
 public static float live(Object owner,float original){
  try{
   float r=target();float[] v=new float[9];((Matrix)field(owner.getClass(),"mMatrix").get(owner)).getValues(v);
   float sx=(float)Math.hypot(v[Matrix.MSCALE_X],v[Matrix.MSKEW_Y]);float sy=(float)Math.hypot(v[Matrix.MSKEW_X],v[Matrix.MSCALE_Y]);
   float scale=(float)Math.sqrt(sx*sy);return Float.isFinite(scale)&&scale>0.0001f?r/scale:original;
  }catch(Throwable error){return original;}
 }
}
