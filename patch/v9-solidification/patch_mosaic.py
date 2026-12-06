from pathlib import Path
import subprocess
w=Path(r'C:\Users\GY\Documents\GitHub\temp\v9-solidification-20261206')
f=w/'services-smali/com/android/server/wm/OplusFlexibleWindowAnimationUtils.smali';s=f.read_text()
call='    invoke-static {v9, v4, v0, v7, v1}, Lcom/android/server/wm/OplusFlexibleWindowAnimationUtils;->drawContentSurfaceScale(Landroid/view/SurfaceControl;Landroid/graphics/Bitmap;Landroid/graphics/Rect;FLandroid/view/SurfaceControl$Transaction;)V'
assert s.count(call)==1
code='''    # Full-resolution clear preview; stock low-resolution v4 remains for Gaussian blur.
    :try_start_fixo_preview
    invoke-virtual/range {p0 .. p0}, Lcom/android/server/wm/WindowContainer;->getSurfaceControl()Landroid/view/SurfaceControl;
    move-result-object v10
    new-instance v11, Landroid/graphics/Rect;
    invoke-virtual {v0}, Landroid/graphics/Rect;->width()I
    move-result v12
    invoke-virtual {v0}, Landroid/graphics/Rect;->height()I
    move-result v13
    invoke-direct {v11, v8, v8, v12, v13}, Landroid/graphics/Rect;-><init>(IIII)V
    invoke-static {v10, v6, v11, v8}, Lcom/android/server/wm/OplusFlexibleWindowAnimationUtils;->getContentSnapShot(Landroid/view/SurfaceControl;Landroid/graphics/Rect;Landroid/graphics/Rect;I)Landroid/graphics/Bitmap;
    move-result-object v10
    if-eqz v10, :fixo_preview_fallback
    invoke-virtual {v10}, Landroid/graphics/Bitmap;->getWidth()I
    move-result v11
    if-ne v11, v12, :fixo_preview_invalid
    invoke-virtual {v10}, Landroid/graphics/Bitmap;->getHeight()I
    move-result v11
    if-ne v11, v13, :fixo_preview_invalid
    :try_end_fixo_preview
    .catch Ljava/lang/Throwable; {:try_start_fixo_preview .. :try_end_fixo_preview} :fixo_preview_exception
    invoke-static {v9, v10, v0, v5, v1}, Lcom/android/server/wm/OplusFlexibleWindowAnimationUtils;->drawContentSurfaceScale(Landroid/view/SurfaceControl;Landroid/graphics/Bitmap;Landroid/graphics/Rect;FLandroid/view/SurfaceControl$Transaction;)V
    invoke-virtual {v10}, Landroid/graphics/Bitmap;->recycle()V
    goto :fixo_preview_done
    :fixo_preview_invalid
    invoke-virtual {v10}, Landroid/graphics/Bitmap;->recycle()V
    goto :fixo_preview_fallback
    :fixo_preview_exception
    move-exception v11
    :fixo_preview_fallback
'''+call+'''
    :fixo_preview_done
'''
s=s.replace(call,code);f.write_text(s)
subprocess.run([r'C:\Program Files\Android\Android Studio\jbr\bin\java.exe','-cp',str(w)+r';E:\工程\github\xiaoxin Oxygen\fixO\tools\apktool_3.0.3.jar','DexEdit','encode',str(w/'services-smali'),str(w/'services-patched.dex'),str(w/'services-classes2.dex')],check=True)
