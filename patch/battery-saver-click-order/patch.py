"""Preserve OEM first-use prompt/consent; gate theme and selection on acceptance."""
from pathlib import Path
import re,json,subprocess
r=Path(__file__).resolve().parent
owner='Lcom/oplus/powermanager/fuelgaue/basic/customized/BatteryModePreference;'
original=(r/'BatteryModePreference-original.smali').read_text(encoding='utf-8')
def methods(s):
    return {m.group().splitlines()[0]:m.group() for m in re.finditer(r'(?ms)^\.method .*?^\.end method',s)}
before=methods(original)
old=before['.method private m()V']
assert old.count('Lj5/g;->j3(Landroid/content/Context;Z)Z')==1
assert 'const/16 v2, 0x32' in old and 'new-instance v1, Lr7/l;' in old
new=f'''.method private m()V
    .locals 4
    iget-object v0, p0, {owner}->t:Landroidx/appcompat/app/b;
    invoke-virtual {{v0}}, Landroidx/appcompat/app/h;->dismiss()V
    invoke-direct {{p0}}, {owner}->fixoRequestPowerSave()Z
    move-result v0
    if-eqz v0, :fixo_done
    invoke-static {{}}, Lcom/android/internal/os/BackgroundThread;->getHandler()Landroid/os/Handler;
    move-result-object v0
    new-instance v1, Lr7/l;
    invoke-direct {{v1, p0}}, Lr7/l;-><init>({owner})V
    const/16 v2, 0x32
    int-to-long v2, v2
    invoke-virtual {{v0, v1, v2, v3}}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z
    :fixo_done
    return-void
.end method'''
source=original.replace(old,new,1)
oldclick=before['.method public onClick(Landroid/view/View;)V']
begin=oldclick.index('    :cond_2\n')
end=oldclick.index('    goto :goto_0',begin)+len('    goto :goto_0')
direct=oldclick[begin:end]
assert direct.count('Lh8/q;->m(Landroid/content/Context;Z)V')==1
assert direct.count('Lj5/g;->j3(Landroid/content/Context;Z)Z')==1
replacement=f'''    :cond_2
    invoke-direct {{p0}}, {owner}->fixoRequestPowerSave()Z
    move-result p1
    if-eqz p1, :goto_0
    iget-object p1, p0, {owner}->p:Landroid/content/Context;
    invoke-static {{p1, v2}}, Lh8/q;->m(Landroid/content/Context;Z)V
    goto :goto_0'''
source=source.replace(oldclick,oldclick[:begin]+replacement+oldclick[end:],1)
source+=f'''

.method private fixoRequestPowerSave()Z
    .locals 2
    iget-object v0, p0, {owner}->p:Landroid/content/Context;
    const/4 v1, 0x1
    invoke-static {{v0, v1}}, Lj5/g;->j3(Landroid/content/Context;Z)Z
    move-result v0
    if-nez v0, :fixo_accepted
    const/4 v0, 0x1
    iput v0, p0, {owner}->o:I
    invoke-direct {{p0}}, {owner}->o()V
    invoke-direct {{p0}}, {owner}->A()V
    const/4 v0, 0x0
    return v0
    :fixo_accepted
    const/4 v0, 0x2
    iput v0, p0, {owner}->o:I
    invoke-direct {{p0}}, {owner}->A()V
    const/4 v0, 0x1
    return v0
.end method
'''
after=methods(source)
changed=[name for name in before if before[name]!=after[name]]
assert sorted(changed)==['.method private m()V','.method public onClick(Landroid/view/View;)V']
assert set(after)-set(before)=={'.method private fixoRequestPowerSave()Z'}
# OEM prompt, preference persistence, delayed theme callback and mode-exit code unchanged.
for signature in [' B()V',' u()V',' v(Landroid/content/DialogInterface;I)V',' w(Landroid/content/DialogInterface;I)V',' x(Landroid/content/DialogInterface;)V']:
    names=[name for name in before if name.endswith(signature)]
    assert len(names)==1,signature
    assert before[names[0]]==after[names[0]],signature
patched=r/'BatteryModePreference-patched.smali'
if patched.exists(): assert patched.read_text(encoding='utf-8')==source
else: patched.write_text(source,encoding='utf-8')
(r/'method-change-assertions.json').write_text(json.dumps({'changed_methods':changed,'added_method':'.method private fixoRequestPowerSave()Z','all_other_original_methods_byte_identical_in_smali':True,'device_tested':False},indent=2))
cp=str(r)+';E:/工程/github/xiaoxin Oxygen/fixO/tools/apktool_3.0.3.jar'
subprocess.run(['javac','-cp',cp,'-d',str(r),str(r/'SingleDexPatch.java')],check=True)
subprocess.run(['java','-Xmx4g','-cp',cp,'SingleDexPatch','build',str(r/'classes2-original.dex'),owner,str(patched),str(r/'classes2-patched-verified.dex')],check=True)
